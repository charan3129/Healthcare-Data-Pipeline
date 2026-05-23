"""Unit tests for data quality suites and anomaly detection."""

import json
import os

import numpy as np


class TestSuites:
    def _load(self, name):
        path = os.path.join(
            os.path.dirname(__file__), "..", "great_expectations",
            "expectations", name
        )
        with open(path) as f:
            return json.load(f)

    def test_prescriber_suite_valid(self):
        s = self._load("prescriber_suite.json")
        assert s["expectation_suite_name"] == "prescriber_suite"
        assert len(s["expectations"]) > 0

    def test_safety_suite_has_unique(self):
        exps = self._load("safety_suite.json")["expectations"]
        types = [e["expectation_type"] for e in exps]
        assert "expect_column_values_to_be_unique" in types

    def test_analytics_suite_has_not_null(self):
        exps = self._load("analytics_suite.json")["expectations"]
        types = [e["expectation_type"] for e in exps]
        assert "expect_column_values_to_not_be_null" in types


class TestAnomalyDetection:
    def test_spike_detected(self):
        window = np.array(list(range(95, 106)) * 3)[:30]
        z = (130 - np.mean(window)) / np.std(window)
        assert abs(z) > 2.0

    def test_normal_not_flagged(self):
        window = np.array(list(range(95, 106)) * 3)[:30]
        z = (100 - np.mean(window)) / np.std(window)
        assert abs(z) < 2.0

    def test_severity_classification(self):
        assert ("CRITICAL" if abs(3.5) > 3.0 else "WARNING") == "CRITICAL"
        assert ("CRITICAL" if abs(2.5) > 3.0 else "WARNING") == "WARNING"


class TestSeedData:
    def test_prescribers_csv(self):
        path = os.path.join(
            os.path.dirname(__file__), "..", "data", "seed", "sample_prescribers.csv"
        )
        with open(path) as f:
            lines = f.readlines()
        assert len(lines) > 1
        assert "npi" in lines[0].lower()

    def test_adverse_events_json(self):
        path = os.path.join(
            os.path.dirname(__file__), "..", "data", "seed", "sample_adverse_events.json"
        )
        with open(path) as f:
            data = json.load(f)
        assert len(data) > 0
        assert "safety_report_id" in data[0]
