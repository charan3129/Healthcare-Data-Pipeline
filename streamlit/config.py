"""Streamlit Dashboard Configuration."""
import os
SNOWFLAKE_CONFIG = {
    "account": os.getenv("SNOWFLAKE_ACCOUNT", ""),
    "user": os.getenv("SNOWFLAKE_USER", ""),
    "password": os.getenv("SNOWFLAKE_PASSWORD", ""),
    "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE", "HEALTHCARE_WH"),
    "database": os.getenv("SNOWFLAKE_DATABASE", "HEALTHCARE_ANALYTICS"),
    "schema": os.getenv("SNOWFLAKE_SCHEMA", "ANALYTICS"),
    "role": os.getenv("SNOWFLAKE_ROLE", "SYSADMIN"),
}
