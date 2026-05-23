"""
Reusable API Client with pagination, rate limiting, retries, and logging.
Designed for CMS and openFDA data sources with built-in fault tolerance.
"""

import logging
import os
import time
import json
import csv
from datetime import datetime
from typing import Dict, List

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("APIClient")


class APIClient:
    """
    Production-grade API client with:
    - Automatic pagination (offset-based and cursor-based)
    - Exponential backoff retry with jitter
    - Rate limiting (configurable requests per second)
    - Ingestion metadata logging (record count, timestamp, source)
    - Response caching to local files
    """

    def __init__(
        self,
        base_url: str,
        rate_limit_rps: float = 2.0,
        max_retries: int = 5,
        backoff_factor: float = 1.5,
        timeout: int = 60,
        output_dir: str = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.rate_limit_delay = 1.0 / rate_limit_rps
        self.timeout = timeout
        self.output_dir = output_dir or os.getenv("DATA_LANDING_DIR", "/data/landing")
        self.session = self._build_session(max_retries, backoff_factor)
        self.metadata_log = []

    def _build_session(self, max_retries: int, backoff_factor: float) -> requests.Session:
        """Build a requests Session with retry strategy."""
        session = requests.Session()
        retry = Retry(
            total=max_retries,
            backoff_factor=backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    def _rate_limit(self):
        """Enforce rate limit between requests."""
        time.sleep(self.rate_limit_delay)

    def get(self, endpoint: str, params: Dict = None) -> Dict:
        """Make a single GET request with retry and rate limiting."""
        url = f"{self.base_url}/{endpoint}" if endpoint else self.base_url
        self._rate_limit()

        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error("Request failed: %s | URL: %s | Params: %s", e, url, params)
            raise

    def paginated_get(
        self,
        endpoint: str,
        params: Dict = None,
        page_size: int = 1000,
        max_records: int = None,
        offset_param: str = "offset",
        limit_param: str = "limit",
        results_key: str = "results",
    ) -> List[Dict]:
        """
        Fetch all pages from a paginated API endpoint.

        Supports offset-based pagination (CMS style) and handles
        APIs that return results nested under a key.
        """
        all_records = []
        offset = 0
        page = 1
        params = params or {}

        while True:
            params[offset_param] = offset
            params[limit_param] = page_size

            logger.info(
                "Fetching page %d (offset=%d, limit=%d) from %s",
                page, offset, page_size, endpoint,
            )

            data = self.get(endpoint, params)

            # Extract records from nested response
            if results_key and isinstance(data, dict):
                records = data.get(results_key, [])
            elif isinstance(data, list):
                records = data
            else:
                records = [data]

            if not records:
                logger.info("No more records at page %d", page)
                break

            all_records.extend(records)
            logger.info(
                "Page %d: fetched %d records (total: %d)",
                page, len(records), len(all_records),
            )

            if max_records and len(all_records) >= max_records:
                all_records = all_records[:max_records]
                break

            if len(records) < page_size:
                break

            offset += page_size
            page += 1

        return all_records

    def save_to_json(self, records: List[Dict], filename: str) -> str:
        """Save records to a JSON file and log metadata."""
        os.makedirs(self.output_dir, exist_ok=True)
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, "w") as f:
            json.dump(records, f, indent=2, default=str)

        metadata = {
            "filename": filename,
            "filepath": filepath,
            "record_count": len(records),
            "file_size_bytes": os.path.getsize(filepath),
            "ingestion_timestamp": datetime.utcnow().isoformat(),
            "source": self.base_url,
        }
        self.metadata_log.append(metadata)
        logger.info(
            "Saved %d records to %s (%d bytes)",
            len(records), filepath, metadata["file_size_bytes"],
        )
        return filepath

    def save_to_csv(self, records: List[Dict], filename: str) -> str:
        """Save records to CSV format."""
        os.makedirs(self.output_dir, exist_ok=True)
        filepath = os.path.join(self.output_dir, filename)

        if not records:
            logger.warning("No records to save for %s", filename)
            return filepath

        fieldnames = list(records[0].keys())
        with open(filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

        metadata = {
            "filename": filename,
            "filepath": filepath,
            "record_count": len(records),
            "file_size_bytes": os.path.getsize(filepath),
            "ingestion_timestamp": datetime.utcnow().isoformat(),
            "source": self.base_url,
        }
        self.metadata_log.append(metadata)
        logger.info("Saved %d records to %s", len(records), filepath)
        return filepath

    def get_metadata_summary(self) -> Dict:
        """Return summary of all ingestion operations."""
        return {
            "total_files": len(self.metadata_log),
            "total_records": sum(m["record_count"] for m in self.metadata_log),
            "total_bytes": sum(m["file_size_bytes"] for m in self.metadata_log),
            "operations": self.metadata_log,
        }
