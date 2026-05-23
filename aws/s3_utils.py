"""
AWS S3 Utilities for staging ingested data files.

Uploads local JSON/CSV files to S3 for Snowflake COPY INTO operations.
Supports partitioned paths by date for incremental loads.
"""

import logging
import os
from datetime import datetime
from typing import List

import boto3
from botocore.exceptions import ClientError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("S3Utils")


class S3Uploader:
    """Upload data files to S3 with date-based partitioning."""

    def __init__(self, bucket: str = None, prefix: str = "healthcare_pipeline"):
        self.bucket = bucket or os.getenv("S3_BUCKET", "healthcare-data-lake")
        self.prefix = prefix
        self.s3 = boto3.client(
            "s3",
            region_name=os.getenv("AWS_REGION", "us-east-1"),
        )

    def upload_file(self, local_path: str, s3_key: str = None) -> str:
        """Upload a single file to S3."""
        if not s3_key:
            date_partition = datetime.utcnow().strftime("%Y/%m/%d")
            filename = os.path.basename(local_path)
            s3_key = f"{self.prefix}/{date_partition}/{filename}"

        try:
            self.s3.upload_file(local_path, self.bucket, s3_key)
            s3_uri = f"s3://{self.bucket}/{s3_key}"
            logger.info("Uploaded: %s -> %s", local_path, s3_uri)
            return s3_uri
        except ClientError as e:
            logger.error("S3 upload failed: %s", e)
            raise

    def upload_directory(self, local_dir: str) -> List[str]:
        """Upload all files in a directory to S3."""
        uploaded = []
        for root, _, files in os.walk(local_dir):
            for filename in files:
                local_path = os.path.join(root, filename)
                s3_uri = self.upload_file(local_path)
                uploaded.append(s3_uri)

        logger.info("Uploaded %d files from %s", len(uploaded), local_dir)
        return uploaded

    def list_files(self, prefix: str = None) -> List[str]:
        """List files in the S3 bucket under a prefix."""
        prefix = prefix or self.prefix
        try:
            response = self.s3.list_objects_v2(
                Bucket=self.bucket, Prefix=prefix
            )
            keys = [obj["Key"] for obj in response.get("Contents", [])]
            return keys
        except ClientError as e:
            logger.error("S3 list failed: %s", e)
            return []
