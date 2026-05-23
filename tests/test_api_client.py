"""Unit tests for the reusable API client."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ingestion"))

from api_client import APIClient  # noqa: E402


class TestAPIClientInit:
    def test_default_config(self):
        client = APIClient(base_url="https://example.com/api")
        assert client.base_url == "https://example.com/api"
        assert client.timeout == 60

    def test_custom_rate_limit(self):
        client = APIClient(base_url="https://example.com", rate_limit_rps=5.0)
        assert client.rate_limit_delay == 0.2

    def test_metadata_starts_empty(self):
        client = APIClient(base_url="https://example.com")
        summary = client.get_metadata_summary()
        assert summary["total_files"] == 0
        assert summary["total_records"] == 0


class TestAPIClientSave:
    def test_save_to_json(self, tmp_path):
        client = APIClient(base_url="https://example.com", output_dir=str(tmp_path))
        records = [{"id": 1, "name": "test"}, {"id": 2, "name": "test2"}]
        filepath = client.save_to_json(records, "test_output.json")
        assert os.path.exists(filepath)
        summary = client.get_metadata_summary()
        assert summary["total_records"] == 2

    def test_save_to_csv(self, tmp_path):
        client = APIClient(base_url="https://example.com", output_dir=str(tmp_path))
        records = [{"col1": "a", "col2": 1}, {"col1": "b", "col2": 2}]
        filepath = client.save_to_csv(records, "test_output.csv")
        assert os.path.exists(filepath)

    def test_save_empty_csv(self, tmp_path):
        client = APIClient(base_url="https://example.com", output_dir=str(tmp_path))
        filepath = client.save_to_csv([], "empty.csv")
        assert filepath.endswith("empty.csv")
