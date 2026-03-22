"""
tests/test_signal.py — Unit tests for the signal model and logger.
"""

import os
import csv
import pytest
import tempfile

from signal import Signal, create_signal
from logger import log_signal


# ── Signal dataclass ─────────────────────────────────────────────────

class TestSignal:

    def _make_signal(self) -> Signal:
        return Signal(
            timestamp="2024-01-15 10:00:00",
            symbol="JFC",
            action="BUY",
            entry_price=248.00,
            stop_loss=235.60,
            take_profit=272.80,
            shares=10,
            total_cost=2480.00,
            risk_amount=124.00,
            risk_pct=0.0155,
            board_lot=10,
        )

    def test_to_dict(self):
        sig = self._make_signal()
        d = sig.to_dict()
        assert d["symbol"] == "JFC"
        assert d["action"] == "BUY"
        assert d["entry_price"] == 248.00
        assert isinstance(d, dict)

    def test_format_contains_symbol(self):
        sig = self._make_signal()
        output = sig.format()
        assert "JFC" in output
        assert "BUY" in output
        assert "248" in output

    def test_format_contains_peso_sign(self):
        sig = self._make_signal()
        output = sig.format()
        assert "₱" in output


# ── create_signal factory ────────────────────────────────────────────

class TestCreateSignal:

    def test_creates_signal(self):
        position = {
            "shares": 100,
            "total_cost": 5000.00,
            "risk_amount": 100.00,
            "risk_pct_actual": 0.0125,
            "board_lot": 100,
        }
        sig = create_signal(
            symbol="BDO",
            action="BUY",
            entry_price=50.00,
            stop_loss=47.50,
            take_profit=55.00,
            position=position,
            timestamp="2024-01-15",
        )
        assert sig.symbol == "BDO"
        assert sig.shares == 100
        assert sig.action == "BUY"


# ── Logger ───────────────────────────────────────────────────────────

class TestLogger:

    def _make_signal(self) -> Signal:
        return Signal(
            timestamp="2024-01-15 10:00:00",
            symbol="JFC",
            action="BUY",
            entry_price=248.00,
            stop_loss=235.60,
            take_profit=272.80,
            shares=10,
            total_cost=2480.00,
            risk_amount=124.00,
            risk_pct=0.0155,
            board_lot=10,
        )

    def test_creates_log_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            sig = self._make_signal()
            path = log_signal(sig, log_dir=tmpdir, log_file="test_log.csv")
            assert os.path.exists(path)

    def test_writes_header_and_row(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            sig = self._make_signal()
            path = log_signal(sig, log_dir=tmpdir, log_file="test_log.csv")

            with open(path) as f:
                reader = csv.reader(f)
                rows = list(reader)

            # Header + 1 data row
            assert len(rows) == 2
            assert "symbol" in rows[0]

    def test_appends_rows(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            sig = self._make_signal()
            log_signal(sig, log_dir=tmpdir, log_file="test_log.csv")
            log_signal(sig, log_dir=tmpdir, log_file="test_log.csv")

            path = os.path.join(tmpdir, "test_log.csv")
            with open(path) as f:
                reader = csv.reader(f)
                rows = list(reader)

            # Header + 2 data rows
            assert len(rows) == 3
