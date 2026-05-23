# Setup Guide

## Prerequisites
- Docker Desktop (v24+) and Docker Compose v2+
- Python 3.9+
- Snowflake account (free trial at https://signup.snowflake.com)
- AWS account (for S3 staging — optional for local testing)

## Step 1: Clone
```bash
git clone <your-repo>
cd Healthcare_Data_Pipeline
```

## Step 2: Configure Environment
```bash
cat > .env << EOF
SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=HEALTHCARE_WH
AWS_REGION=us-east-1
S3_BUCKET=your-bucket
EOF
```

## Step 3: Snowflake DDL
Run in order in Snowflake Worksheets:
1. `snowflake/ddl/01_database_setup.sql`
2. `snowflake/ddl/02_raw_tables.sql`
3. `snowflake/ddl/03_analytics_tables.sql`
4. `snowflake/ddl/04_views.sql`

## Step 4: Start Services
```bash
docker-compose up -d
```

## Step 5: Access
| Service | URL | Credentials |
|---------|-----|-------------|
| Airflow | http://localhost:8080 | admin / admin |
| Streamlit | http://localhost:8501 | — |

## Step 6: Run Tests
```bash
pip install pytest numpy requests
pytest tests/ -v
```

## HIPAA Awareness
This pipeline uses publicly available CMS and openFDA datasets only.
No Protected Health Information (PHI) is ingested or stored.
All NPI numbers in seed data are synthetic. When adapting for production,
ensure proper access controls, encryption at rest and in transit,
audit logging, and BAA agreements with cloud providers.
