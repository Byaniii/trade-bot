"""
tests/test_data_loader.py — Unit tests for the data loader module.

Tests CSV loading and validation only (fastquant tests require network).
"""

import pytest
import pandas as pd
from pathlib import Path
from unittest.mock import patch

from data_loader import load_from_csv, load_from_api, load, _validate


# ── Fixtures ─────────────────────────────────────────────────────────

SAMPLE_DATA_DIR = str(Path(__file__).parent.parent / "data")


# ── load_from_csv ────────────────────────────────────────────────────

class TestLoadFromCsv:
    """CSV loading with the sample data file."""

    def test_loads_sample_csv(self):
        df = load_from_csv("sample", data_dir=SAMPLE_DATA_DIR)
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 30
        assert df.index.name == "Date"

    def test_has_required_columns(self):
        df = load_from_csv("sample", data_dir=SAMPLE_DATA_DIR)
        for col in ("Open", "High", "Low", "Close", "Volume"):
            assert col in df.columns

    def test_sorted_ascending(self):
        df = load_from_csv("sample", data_dir=SAMPLE_DATA_DIR)
        dates = df.index.tolist()
        assert dates == sorted(dates)

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_from_csv("NONEXISTENT", data_dir=SAMPLE_DATA_DIR)


# ── load (dispatch) ─────────────────────────────────────────────────

class TestLoad:
    """The load() dispatcher."""

    @patch("data_loader.load_from_csv")
    def test_csv_source(self, mock_csv):
        mock_csv.return_value = pd.DataFrame()
        load("JFC", source="csv", data_dir="data")
        mock_csv.assert_called_once_with("JFC", data_dir="data")

    @patch("data_loader.load_from_api")
    def test_api_source(self, mock_api):
        mock_api.return_value = pd.DataFrame()
        load("JFC", source="api")
        mock_api.assert_called_once_with("JFC", lookback_days=None)

    def test_invalid_source(self):
        with pytest.raises(ValueError, match="Unknown data source"):
            load("sample", source="invalid")


# ── _validate ────────────────────────────────────────────────────────

class TestValidate:
    """Column validation."""

    def test_missing_column_raises(self):
        df = pd.DataFrame({"Open": [1], "High": [2], "Low": [1]})
        with pytest.raises(ValueError, match="missing columns"):
            _validate(df, "TEST")

    def test_valid_dataframe(self):
        df = pd.DataFrame({
            "Date": ["2024-01-01"],
            "Open": [1.0],
            "High": [2.0],
            "Low": [0.5],
            "Close": [1.5],
            "Volume": [1000],
        })
        result = _validate(df, "TEST")
        assert result.index.name == "Date"
        assert len(result) == 1
