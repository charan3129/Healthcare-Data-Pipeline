"""
CMS Medicare Data Ingestion.

Pulls data from CMS public APIs:
- Medicare Part D Prescribers
- Drug Spending by Manufacturer
- Provider Utilization and Payment Data

Uses the reusable APIClient for pagination, retries, and rate limiting.
"""

import logging
import os
from datetime import datetime
from typing import Dict

from api_client import APIClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("CMSIngestion")

# CMS Data API base URL
CMS_BASE_URL = "https://data.cms.gov/data-api/v1/dataset"

# Dataset identifiers (CMS CKAN resource IDs)
DATASETS = {
    "part_d_prescribers": {
        "endpoint": "0e58-e998/data",
        "description": "Medicare Part D Prescribers by Provider",
        "filename": "cms_part_d_prescribers.json",
    },
    "drug_spending": {
        "endpoint": "f245-9d69/data",
        "description": "Medicare Part D Drug Spending Dashboard",
        "filename": "cms_drug_spending.json",
    },
    "provider_utilization": {
        "endpoint": "6b37-y4ad/data",
        "description": "Provider Utilization and Payment Data",
        "filename": "cms_provider_utilization.json",
    },
}


class CMSIngestion:
    """Handles ingestion of CMS Medicare datasets."""

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or os.getenv(
            "CMS_LANDING_DIR", "data/landing/cms"
        )
        self.client = APIClient(
            base_url=CMS_BASE_URL,
            rate_limit_rps=1.5,
            max_retries=5,
            output_dir=self.output_dir,
        )
        self.run_timestamp = datetime.utcnow().isoformat()

    def ingest_part_d_prescribers(self, max_records: int = 5000) -> str:
        """Pull Medicare Part D prescriber data."""
        ds = DATASETS["part_d_prescribers"]
        logger.info("Ingesting: %s", ds["description"])

        records = self.client.paginated_get(
            endpoint=ds["endpoint"],
            page_size=1000,
            max_records=max_records,
            results_key=None,
        )

        filepath = self.client.save_to_json(records, ds["filename"])
        logger.info("Part D Prescribers: %d records saved", len(records))
        return filepath

    def ingest_drug_spending(self, max_records: int = 5000) -> str:
        """Pull Medicare drug spending data."""
        ds = DATASETS["drug_spending"]
        logger.info("Ingesting: %s", ds["description"])

        records = self.client.paginated_get(
            endpoint=ds["endpoint"],
            page_size=1000,
            max_records=max_records,
            results_key=None,
        )

        filepath = self.client.save_to_json(records, ds["filename"])
        logger.info("Drug Spending: %d records saved", len(records))
        return filepath

    def ingest_provider_utilization(self, max_records: int = 5000) -> str:
        """Pull provider utilization and payment data."""
        ds = DATASETS["provider_utilization"]
        logger.info("Ingesting: %s", ds["description"])

        records = self.client.paginated_get(
            endpoint=ds["endpoint"],
            page_size=1000,
            max_records=max_records,
            results_key=None,
        )

        filepath = self.client.save_to_json(records, ds["filename"])
        logger.info("Provider Utilization: %d records saved", len(records))
        return filepath

    def ingest_all(self, max_records: int = 5000) -> Dict:
        """Run full CMS ingestion pipeline."""
        logger.info("Starting full CMS ingestion at %s", self.run_timestamp)

        results = {}
        results["part_d"] = self.ingest_part_d_prescribers(max_records)
        results["drug_spending"] = self.ingest_drug_spending(max_records)
        results["provider_util"] = self.ingest_provider_utilization(max_records)

        summary = self.client.get_metadata_summary()
        logger.info(
            "CMS ingestion complete: %d files, %d total records",
            summary["total_files"],
            summary["total_records"],
        )
        return summary


def main():
    ingestion = CMSIngestion()
    summary = ingestion.ingest_all(max_records=2000)
    logger.info("Summary: %s", summary)


if __name__ == "__main__":
    main()
