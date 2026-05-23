# Healthcare Data Pipeline

End-to-end healthcare analytics pipeline that ingests real data from CMS Medicare APIs and openFDA, stages through AWS S3, loads into Snowflake, transforms with dbt into a Kimball star schema, validates with Great Expectations, orchestrates with Airflow, and visualizes prescribing patterns and drug safety insights through a Streamlit dashboard.

## Architecture

> **[View Architecture Diagram (PDF)](docs/architecture_diagram.pdf)** — Full system architecture with all components
>
> **[View Pipeline Flowchart (PDF)](docs/pipeline_flowchart.pdf)** — Step-by-step data flow with inputs and outputs

```
  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
  │  CMS Medicare │      │   openFDA    │      │    AWS S3    │
  │   APIs        │─────▶│   API        │─────▶│   Staging    │
  │  (Weekly)     │      │  (Daily)     │      │  (Landing)   │
  └──────┬───────┘      └──────┬───────┘      └──────┬───────┘
         │                      │                      │
         └──────────────────────┴──────────────────────┘
                                │
                    ┌───────────▼───────────┐
                    │     Snowflake         │
                    │  RAW → STAGING → ANALYTICS │
                    └───────────┬───────────┘
                                │
         ┌──────────────────────┼──────────────────────┐
         │                      │                      │
  ┌──────▼──────┐      ┌───────▼───────┐      ┌───────▼──────┐
  │    dbt      │      │    Great      │      │   Streamlit  │
  │  Models +   │      │ Expectations  │      │  Dashboard   │
  │   Tests     │      │  Validation   │      │  (Analytics) │
  └─────────────┘      └───────────────┘      └──────────────┘
                                │
                    ┌───────────▼───────────┐
                    │    Apache Airflow     │
                    │  Weekly CMS + Daily FDA │
                    └───────────────────────┘
```

## Data Flow

| Step | Component | What Happens | Output |
|------|-----------|-------------|--------|
| 1 | Python Ingestion | Reusable API client with pagination, rate limiting, retries pulls from CMS + openFDA | JSON files in landing directory |
| 2 | AWS S3 Upload | boto3 uploads files with date-partitioned paths | Staged files in S3 bucket |
| 3 | Snowflake COPY INTO | Loads raw JSON into RAW schema tables (immutable) | 4 raw tables (prescribers, drug_spending, provider_util, adverse_events) |
| 4 | dbt Staging | Views that clean, deduplicate, type-cast, standardize names | Staging views in Snowflake |
| 5 | dbt Intermediate | Joins prescriber data with drug spending and provider info | Enriched ephemeral models |
| 6 | dbt Marts | Star schema: fact_prescriptions, dim_providers, dim_drugs, agg_drug_safety | Gold tables with surrogate keys |
| 7 | Great Expectations | 3 suites: prescriber validation, safety data checks, analytics integrity | Validation reports + anomaly alerts |
| 8 | Airflow | Weekly CMS DAG + Daily FDA DAG with SLA monitoring and email alerts | Automated orchestration |
| 9 | Streamlit | Dashboard: top drugs by state, spending trends, adverse events, provider patterns | Interactive charts with filters |

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Ingestion | Python (requests, boto3) | API client with pagination and retries |
| Cloud Storage | AWS S3 | Staging area for Snowflake loading |
| Data Warehouse | Snowflake | RAW/STAGING/ANALYTICS schemas |
| Transformation | dbt | SQL models, automated testing, docs |
| Data Quality | Great Expectations | Validation suites + anomaly detection |
| Orchestration | Apache Airflow | Weekly + daily scheduling with SLA |
| Dashboard | Streamlit + Plotly | Interactive healthcare analytics |
| Containerization | Docker Compose | Airflow + Streamlit deployment |
| CI/CD | GitHub Actions | Lint, test, validate |

## Quick Start

```bash
git clone <your-repo>
cd Healthcare_Data_Pipeline

# Configure
cat > .env << EOF
SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
AWS_REGION=us-east-1
S3_BUCKET=your-bucket
EOF

# Start services
docker-compose up -d

# Run tests
pip install pytest numpy requests
pytest tests/ -v
```

| Service | URL | Credentials |
|---------|-----|-------------|
| Airflow | http://localhost:8080 | admin / admin |
| Streamlit | http://localhost:8501 | — |

## Documentation

- [Setup Guide](docs/SETUP_GUIDE.md) — Environment setup and HIPAA awareness
- [Data Dictionary](docs/DATA_DICTIONARY.md) — All tables and columns
- [Architecture Diagram](docs/architecture_diagram.pdf) — System architecture
- [Pipeline Flowchart](docs/pipeline_flowchart.pdf) — Data flow steps

## License

MIT License
