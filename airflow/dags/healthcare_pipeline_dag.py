"""
Airflow DAG: Healthcare Data Pipeline.
Weekly CMS pull, daily openFDA pull, then: ingest -> load -> dbt -> test -> alert.
"""
import os
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.email import EmailOperator
from airflow.utils.trigger_rule import TriggerRule

default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "email": [os.getenv("ALERT_EMAIL", "alerts@example.com")],
    "email_on_failure": True,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "sla": timedelta(hours=2),
}

# Weekly CMS DAG
cms_dag = DAG(
    dag_id="healthcare_cms_weekly",
    default_args=default_args,
    description="Weekly CMS Medicare data ingestion and transformation",
    schedule_interval="0 6 * * 0",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["healthcare", "cms", "weekly"],
)

def run_cms_ingestion(**ctx):
    import sys
    sys.path.insert(0, "/opt/pipeline/ingestion")
    from cms_ingestion import CMSIngestion
    summary = CMSIngestion().ingest_all(max_records=5000)
    ctx["ti"].xcom_push(key="cms_summary", value=str(summary))

def run_s3_upload(**ctx):
    import sys
    sys.path.insert(0, "/opt/pipeline/aws")
    from s3_utils import S3Uploader
    uploader = S3Uploader()
    uploaded = uploader.upload_directory("data/landing/cms")
    ctx["ti"].xcom_push(key="uploaded_files", value=str(uploaded))

ingest_cms = PythonOperator(task_id="ingest_cms", python_callable=run_cms_ingestion, dag=cms_dag)
upload_s3 = PythonOperator(task_id="upload_to_s3", python_callable=run_s3_upload, dag=cms_dag)
dbt_run = BashOperator(task_id="dbt_run", bash_command="cd /opt/dbt && dbt run", dag=cms_dag)
dbt_test = BashOperator(task_id="dbt_test", bash_command="cd /opt/dbt && dbt test", dag=cms_dag)
ge_validate = BashOperator(task_id="ge_validate",
    bash_command="cd /opt/great_expectations && great_expectations checkpoint run healthcare_checkpoint", dag=cms_dag)
notify_ok = EmailOperator(task_id="notify_success", to=os.getenv("ALERT_EMAIL","alerts@example.com"),
    subject="[OK] Healthcare CMS Pipeline Complete", html_content="CMS pipeline done: {{ ds }}",
    trigger_rule=TriggerRule.ALL_SUCCESS, dag=cms_dag)
notify_fail = EmailOperator(task_id="notify_failure", to=os.getenv("ALERT_EMAIL","alerts@example.com"),
    subject="[ALERT] Healthcare CMS Pipeline Failed", html_content="CMS pipeline failed: {{ ds }}",
    trigger_rule=TriggerRule.ONE_FAILED, dag=cms_dag)

ingest_cms >> upload_s3 >> dbt_run >> dbt_test >> ge_validate >> [notify_ok, notify_fail]

# Daily openFDA DAG
fda_dag = DAG(
    dag_id="healthcare_fda_daily",
    default_args=default_args,
    description="Daily openFDA adverse events ingestion",
    schedule_interval="0 8 * * *",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["healthcare", "fda", "daily"],
)

def run_fda_ingestion(**ctx):
    import sys
    sys.path.insert(0, "/opt/pipeline/ingestion")
    from openfda_ingestion import OpenFDAIngestion
    summary = OpenFDAIngestion().run_daily_pull()
    ctx["ti"].xcom_push(key="fda_summary", value=str(summary))

ingest_fda = PythonOperator(task_id="ingest_fda", python_callable=run_fda_ingestion, dag=fda_dag)
dbt_run_fda = BashOperator(task_id="dbt_run", bash_command="cd /opt/dbt && dbt run --select agg_drug_safety", dag=fda_dag)
notify_fda = EmailOperator(task_id="notify_complete", to=os.getenv("ALERT_EMAIL","alerts@example.com"),
    subject="[OK] FDA Daily Pull Complete", html_content="FDA ingestion done: {{ ds }}",
    trigger_rule=TriggerRule.ALL_SUCCESS, dag=fda_dag)

ingest_fda >> dbt_run_fda >> notify_fda
