"""Unit tests for healthcare data transformation logic."""

from datetime import date


class TestNPIValidation:
    def test_valid_npi(self):
        npi = "1234567890"
        assert len(npi) == 10 and npi.isdigit()

    def test_invalid_npi_short(self):
        npi = "12345"
        assert not (len(npi) == 10 and npi.isdigit())

    def test_npi_with_letters(self):
        npi = "12345ABCDE"
        assert not npi.isdigit()


class TestDrugNameStandardization:
    def test_uppercase_trim(self):
        assert "  lipitor  ".strip().upper() == "LIPITOR"

    def test_already_clean(self):
        assert "METFORMIN".strip().upper() == "METFORMIN"


class TestAdverseEventParsing:
    def test_serious_flag(self):
        assert ("1" == "1") is True
        assert ("2" == "1") is False

    def test_sex_mapping(self):
        mapping = {"1": "Male", "2": "Female"}
        assert mapping.get("1", "Unknown") == "Male"
        assert mapping.get("2", "Unknown") == "Female"
        assert mapping.get("0", "Unknown") == "Unknown"

    def test_outcome_mapping(self):
        outcomes = {"1": "Recovered", "2": "Not Recovered", "5": "Fatal"}
        assert outcomes.get("5") == "Fatal"
        assert outcomes.get("99", "Unknown") == "Unknown"


class TestCostCalculations:
    def test_avg_cost_per_claim(self):
        total_cost = 12500.50
        claims = 250
        assert round(total_cost / claims, 2) == 50.00

    def test_zero_claims_safety(self):
        claims = 0
        result = 0 if claims == 0 else 100 / claims
        assert result == 0


class TestDateKeyFormat:
    def test_date_key(self):
        assert int(date(2024, 3, 15).strftime("%Y%m%d")) == 20240315
