"""Tests for T07: Payment allocation, credits, returns, and financial outputs."""

import os
import sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.payments import (
    _round2, _fmt, allocate_payments, use_credits, process_returns,
    write_allocations, write_unmatched, write_credits, write_owed, write_open_items,
)
from club_admin.datatypes import OpenItem, BankLine


def test_round2_basic():
    """Test _round2 rounds to 2 decimal places."""
    assert _round2(1.234) == 1.23
    assert _round2(1.235) == 1.24
    assert _round2(1.236) == 1.24
    assert _round2(100.0) == 100.0
    assert _round2(0.005) == 0.01


def test_fmt_basic():
    """Test _fmt formats to 2 decimal places."""
    assert _fmt(1.23) == "1.23"
    assert _fmt(1.0) == "1.00"
    assert _fmt(100.0) == "100.00"
    assert _fmt(0.0) == "0.00"


def test_allocate_payments_empty():
    """Test allocate_payments with no matching."""
    data = {"matched": None, "open_items": []}
    allocate_payments(data)
    assert data["allocations"] == []
    assert data["unmatched"] == []
    assert data["credits"] == []


def test_allocate_payments_with_allocations():
    """Test allocate_payments with matching allocations."""
    matched = {
        "allocations": [
            {"booking_id": "B001", "date": "2026-01-15", "member_id": "M001",
             "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 120.0},
        ],
        "unmatched_payments": [],
        "credits": [],
    }
    open_items = [
        OpenItem("M001", 2026, "fee", "2026-01-01", 120.0, 120.0),
    ]
    data = {"matched": matched, "open_items": open_items}
    allocate_payments(data)
    assert len(data["allocations"]) == 1
    assert data["allocations"][0]["booking_id"] == "B001"
    assert data["allocations"][0]["amount"] == 120.0


def test_allocate_payments_with_unmatched():
    """Test allocate_payments with unmatched payments."""
    matched = {
        "allocations": [],
        "unmatched_payments": [
            {"booking_id": "B002", "date": "2026-01-15", "amount": 50.0,
             "sender": "Unknown", "reference": "", "reason": "no_match"},
        ],
        "credits": [],
    }
    data = {"matched": matched, "open_items": []}
    allocate_payments(data)
    assert len(data["unmatched"]) == 1
    assert data["unmatched"][0]["booking_id"] == "B002"


def test_use_credits_basic():
    """Test use_credits applies credits to open items."""
    allocations = []
    open_items = [
        OpenItem("M001", 2026, "fee", "2026-01-01", 120.0, 120.0),
    ]
    credits_prev = pd.DataFrame([{"member_id": "M001", "amount": 80.0}])
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "allocations": allocations,
        "open_items": open_items,
        "credits_prev": credits_prev,
        "config": config,
    }
    use_credits(data)
    # Credit is used once (total 80.0), reducing open item by 80.0
    r47_allocs = [a for a in data["allocations"] if a["rule"] == "R-47"]
    assert len(r47_allocs) == 1
    assert r47_allocs[0]["amount"] == 80.0
    # Open item should be reduced by 80.0
    assert open_items[0].amount_open == 40.0


def test_use_credits_partial():
    """Test use_credits with partial credit."""
    allocations = []
    open_items = [
        OpenItem("M001", 2026, "fee", "2026-01-01", 50.0, 50.0),
    ]
    credits_prev = pd.DataFrame([{"member_id": "M001", "amount": 80.0}])
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "allocations": allocations,
        "open_items": open_items,
        "credits_prev": credits_prev,
        "config": config,
    }
    use_credits(data)
    # Credit should be used up (50.0 for fee, remaining 30.0 is lost - credits never paid out)
    assert open_items[0].amount_open == 0.0


def test_use_credits_empty():
    """Test use_credits with no credits."""
    allocations = []
    open_items = [
        OpenItem("M001", 2026, "fee", "2026-01-01", 120.0, 120.0),
    ]
    credits_prev = pd.DataFrame()
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "allocations": allocations,
        "open_items": open_items,
        "credits_prev": credits_prev,
        "config": config,
    }
    use_credits(data)
    r47_allocs = [a for a in data["allocations"] if a["rule"] == "R-47"]
    assert len(r47_allocs) == 0


def test_use_credits_multiple_members():
    """Test use_credits with credits for multiple members."""
    allocations = []
    open_items = [
        OpenItem("M001", 2026, "fee", "2026-01-01", 120.0, 120.0),
        OpenItem("M002", 2026, "fee", "2026-01-01", 120.0, 120.0),
    ]
    credits_prev = pd.DataFrame([
        {"member_id": "M001", "amount": 50.0},
        {"member_id": "M002", "amount": 30.0},
    ])
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "allocations": allocations,
        "open_items": open_items,
        "credits_prev": credits_prev,
        "config": config,
    }
    use_credits(data)
    r47_allocs = [a for a in data["allocations"] if a["rule"] == "R-47"]
    assert len(r47_allocs) == 2
    assert open_items[0].amount_open == 70.0  # 120 - 50
    assert open_items[1].amount_open == 90.0  # 120 - 30


def test_use_credits_multiple_items():
    """Test use_credits with multiple open items per member."""
    allocations = []
    open_items = [
        OpenItem("M001", 2026, "fee", "2026-01-01", 60.0, 60.0),
        OpenItem("M001", 2026, "event", "2026-05-01", 40.0, 40.0),
    ]
    credits_prev = pd.DataFrame([{"member_id": "M001", "amount": 70.0}])
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "allocations": allocations,
        "open_items": open_items,
        "credits_prev": credits_prev,
        "config": config,
    }
    use_credits(data)
    r47_allocs = [a for a in data["allocations"] if a["rule"] == "R-47"]
    # Should use 60.0 for fee and 10.0 for event (total 70.0)
    assert len(r47_allocs) == 2
    assert open_items[0].amount_open == 0.0  # 60 - 60
    assert open_items[1].amount_open == 30.0  # 40 - 10


if __name__ == "__main__":
    import unittest
    suite = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    print(f"RESULT passed={result.testsRun - len(result.failures) - len(result.errors)} failed={len(result.failures) + len(result.errors)}")
    sys.exit(1 if result.failures or result.errors else 0)
