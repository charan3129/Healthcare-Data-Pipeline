"""
openFDA Adverse Events Ingestion.

Pulls adverse event reports from the openFDA Drug Adverse Events API.
Supports incremental date-based pulls and full historical loads.
"""

import logging
import os
from datetime import datetime, timedelta
from typing import Dict

from api_client import APIClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("OpenFDAIngestion")

OPENFDA_BASE_URL = "https://api.fda.gov/drug"


class OpenFDAIngestion:
    """Handles ingestion of openFDA adverse event data."""

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or os.getenv(
            "FDA_LANDING_DIR", "data/landing/openfda"
        )
        self.client = APIClient(
            base_url=OPENFDA_BASE_URL,
            rate_limit_rps=2.0,
            max_retries=5,
            output_dir=self.output_dir,
        )

    def ingest_adverse_events(
        self,
        start_date: str = None,
        end_date: str = None,
        max_records: int = 5000,
    ) -> str:
        """
        Pull adverse event reports from openFDA.

        Args:
            start_date: Start date in YYYYMMDD format.
            end_date: End date in YYYYMMDD format.
            max_records: Maximum records to fetch.
        """
        if not start_date:
            start_date = (datetime.utcnow() - timedelta(days=90)).strftime("%Y%m%d")
        if not end_date:
            end_date = datetime.utcnow().strftime("%Y%m%d")

        logger.info(
            "Ingesting adverse events: %s to %s (max %d)",
            start_date, end_date, max_records,
        )

        params = {
            "search": f"receivedate:[{start_date}+TO+{end_date}]",
            "limit": min(max_records, 100),
        }

        records = self.client.paginated_get(
            endpoint="event.json",
            params=params,
            page_size=100,
            max_records=max_records,
            offset_param="skip",
            limit_param="limit",
            results_key="results",
        )

        filename = f"fda_adverse_events_{start_date}_{end_date}.json"
        filepath = self.client.save_to_json(records, filename)
        logger.info("Adverse events: %d records saved", len(records))
        return filepath

    def ingest_drug_labels(self, drug_name: str, max_records: int = 100) -> str:
        """Pull drug label information for a specific drug."""
        logger.info("Fetching drug labels for: %s", drug_name)

        params = {
            "search": f'openfda.brand_name:"{drug_name}"',
            "limit": min(max_records, 100),
        }

        data = self.client.get("label.json", params)
        records = data.get("results", [])

        filename = f"fda_labels_{drug_name.lower().replace(' ', '_')}.json"
        filepath = self.client.save_to_json(records, filename)
        return filepath

    def run_daily_pull(self) -> Dict:
        """Run daily incremental adverse events pull."""
        yesterday = (datetime.utcnow() - timedelta(days=1)).strftime("%Y%m%d")
        today = datetime.utcnow().strftime("%Y%m%d")

        logger.info("Running daily pull: %s to %s", yesterday, today)
        self.ingest_adverse_events(
            start_date=yesterday,
            end_date=today,
            max_records=10000,
        )

        return self.client.get_metadata_summary()


def main():
    ingestion = OpenFDAIngestion()
    ingestion.ingest_adverse_events(max_records=1000)
    summary = ingestion.client.get_metadata_summary()
    logger.info("Summary: %s", summary)


if __name__ == "__main__":
    main()
