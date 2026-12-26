"""Tests for T06: Open items from previous years and fees."""

import csv
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.open_items import (
    create_open_items,
    compute_owed,
    round_half_up,
)


def test_round_half_up():
    """Test the round_half_up function."""
    assert round_half_up(0.5) == 0.5
    assert round_half_up(0.55) == 0.55
    assert round_half_up(1.5) == 1.5
    assert round_half_up(60) == 60.0
    assert round_half_up(120 / 2) == 60.0
    assert round_half_up(80 / 2) == 40.0
    assert round_half_up(60 / 2) == 30.0
    assert round_half_up(40 / 2) == 20.0
    assert round_half_up(0.005) == 0.01
    assert round_half_up(0.015) == 0.02
    print("test_round_half_up: PASS")


def test_create_open_items_empty():
    """Test create_open_items with empty inputs."""
    members = []
    fees = []
    open_items_prev = []
    config = {"year": 2026}
    
    items = create_open_items(members, fees, open_items_prev, config)
    assert items == []
    print("test_create_open_items_empty: PASS")


def test_create_open_items_from_prev():
    """Test creating open items from previous year items."""
    members = []
    fees = []
    open_items_prev = [
        {"member_id": "M0001", "year": "2025", "kind": "fee", "amount": "60.00"},
        {"member_id": "M0001", "year": "2024", "kind": "reminder_fee", "amount": "20.00"},
    ]
    config = {"year": 2026}
    
    items = create_open_items(members, fees, open_items_prev, config)
    
    # Should have 2 items
    assert len(items) == 2
    
    # First item: M0001, 2024, reminder_fee
    assert items[0]["member_id"] == "M0001"
    assert items[0]["year"] == 2024
    assert items[0]["kind"] == "reminder_fee"
    assert items[0]["date"] == "2024-01-01"
    assert items[0]["amount_original"] == 20.0
    assert items[0]["amount_open"] == 20.0
    
    # Second item: M0001, 2025, fee
    assert items[1]["member_id"] == "M0001"
    assert items[1]["year"] == 2025
    assert items[1]["kind"] == "fee"
    assert items[1]["date"] == "2025-01-01"
    assert items[1]["amount_original"] == 60.0
    assert items[1]["amount_open"] == 60.0
    
    print("test_create_open_items_from_prev: PASS")


def test_create_open_items_from_fees():
    """Test creating fee items from fees.csv."""
    members = [
        {"member_id": "M0001", "first_name": "John", "last_name": "Doe", "birth_date": "1990-01-01",
         "street": "123 Main St", "zip": "12345", "city": "City", "email": "john@example.com",
         "iban": "", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Jane", "last_name": "Doe", "birth_date": "1995-06-15",
         "street": "456 Oak St", "zip": "12345", "city": "City", "email": "jane@example.com",
         "iban": "", "family_id": "", "status": "regular", "joined": "2026-06-15", "left": ""},
    ]
    fees = [
        {"member_id": "M0001", "year": "2026", "class_h1": "adult", "class_h2": "adult",
         "fee_h1": "60.00", "fee_h2": "60.00", "discount": "0.00", "family_reduction": "0.00", "fee": "120.00"},
        {"member_id": "M0002", "year": "2026", "class_h1": "", "class_h2": "adult",
         "fee_h1": "0.00", "fee_h2": "60.00", "discount": "0.00", "family_reduction": "0.00", "fee": "60.00"},
    ]
    open_items_prev = []
    config = {"year": 2026}
    
    items = create_open_items(members, fees, open_items_prev, config)
    
    # Should have 2 items
    assert len(items) == 2
    
    # M0001: fee 120.00, date 2026-01-01 (joined 2020-01-01, earlier than 2026-01-01)
    assert items[0]["member_id"] == "M0001"
    assert items[0]["year"] == 2026
    assert items[0]["kind"] == "fee"
    assert items[0]["date"] == "2026-01-01"
    assert items[0]["amount_original"] == 120.0
    assert items[0]["amount_open"] == 120.0
    
    # M0002: fee 60.00, date 2026-06-15 (joined 2026-06-15, later than 2026-01-01)
    assert items[1]["member_id"] == "M0002"
    assert items[1]["year"] == 2026
    assert items[1]["kind"] == "fee"
    assert items[1]["date"] == "2026-06-15"
    assert items[1]["amount_original"] == 60.0
    assert items[1]["amount_open"] == 60.0
    
    print("test_create_open_items_from_fees: PASS")


def test_create_open_items_sorting():
    """Test R-30 sorting: older year first, within year by kind, then date, then event_id."""
    members = [
        {"member_id": "M0001", "first_name": "John", "last_name": "Doe", "birth_date": "1990-01-01",
         "street": "123 Main St", "zip": "12345", "city": "City", "email": "john@example.com",
         "iban": "", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
    ]
    fees = [
        {"member_id": "M0001", "year": "2026", "class_h1": "adult", "class_h2": "adult",
         "fee_h1": "60.00", "fee_h2": "60.00", "discount": "0.00", "family_reduction": "0.00", "fee": "120.00"},
    ]
    open_items_prev = [
        {"member_id": "M0001", "year": "2025", "kind": "fee", "amount": "50.00"},
        {"member_id": "M0001", "year": "2025", "kind": "reminder_fee", "amount": "20.00"},
        {"member_id": "M0001", "year": "2024", "kind": "fee", "amount": "40.00"},
    ]
    config = {"year": 2026}
    
    items = create_open_items(members, fees, open_items_prev, config)
    
    # Expected order:
    # 1. M0001, 2024, fee (older year first)
    # 2. M0001, 2025, fee (within 2025, fee comes before reminder_fee)
    # 3. M0001, 2025, reminder_fee
    # 4. M0001, 2026, fee
    
    assert len(items) == 4
    assert items[0]["year"] == 2024 and items[0]["kind"] == "fee"
    assert items[1]["year"] == 2025 and items[1]["kind"] == "fee"
    assert items[2]["year"] == 2025 and items[2]["kind"] == "reminder_fee"
    assert items[3]["year"] == 2026 and items[3]["kind"] == "fee"
    
    print("test_create_open_items_sorting: PASS")


def test_compute_owed_basic():
    """Test compute_owed with basic input."""
    open_items = [
        {"member_id": "M0001", "year": 2025, "kind": "fee", "date": "2025-01-01",
         "amount_original": 60.0, "amount_open": 60.0},
        {"member_id": "M0001", "year": 2026, "kind": "fee", "date": "2026-01-01",
         "amount_original": 120.0, "amount_open": 80.0},
        {"member_id": "M0002", "year": 2026, "kind": "fee", "date": "2026-01-01",
         "amount_original": 80.0, "amount_open": 80.0},
        {"member_id": "M0003", "year": 2026, "kind": "fee", "date": "2026-01-01",
         "amount_original": 100.0, "amount_open": 0.0},  # zero amount_open should be excluded
    ]
    
    owed = compute_owed(open_items)
    
    # M0003 has amount_open = 0, so should not appear
    member_ids = [o["member_id"] for o in owed]
    assert "M0003" not in member_ids
    
    # M0001: 60.0 + 80.0 = 140.0
    m0001 = [o for o in owed if o["member_id"] == "M0001"][0]
    assert m0001["amount"] == 140.0
    
    # M0002: 80.0
    m0002 = [o for o in owed if o["member_id"] == "M0002"][0]
    assert m0002["amount"] == 80.0
    
    print("test_compute_owed_basic: PASS")


def test_compute_owed_sorting():
    """Test that compute_owed returns members sorted by member_id."""
    open_items = [
        {"member_id": "M0003", "year": 2026, "kind": "fee", "date": "2026-01-01",
         "amount_original": 100.0, "amount_open": 100.0},
        {"member_id": "M0001", "year": 2026, "kind": "fee", "date": "2026-01-01",
         "amount_original": 100.0, "amount_open": 100.0},
        {"member_id": "M0002", "year": 2026, "kind": "fee", "date": "2026-01-01",
         "amount_original": 100.0, "amount_open": 100.0},
    ]
    
    owed = compute_owed(open_items)
    
    member_ids = [o["member_id"] for o in owed]
    assert member_ids == ["M0001", "M0002", "M0003"]
    
    print("test_compute_owed_sorting: PASS")


def test_create_open_items_mixed():
    """Test create_open_items with both prev items and fees."""
    members = [
        {"member_id": "M0001", "first_name": "John", "last_name": "Doe", "birth_date": "1990-01-01",
         "street": "123 Main St", "zip": "12345", "city": "City", "email": "john@example.com",
         "iban": "", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
    ]
    fees = [
        {"member_id": "M0001", "year": "2026", "class_h1": "adult", "class_h2": "adult",
         "fee_h1": "60.00", "fee_h2": "60.00", "discount": "0.00", "family_reduction": "0.00", "fee": "120.00"},
    ]
    open_items_prev = [
        {"member_id": "M0001", "year": "2025", "kind": "fee", "amount": "50.00"},
    ]
    config = {"year": 2026}
    
    items = create_open_items(members, fees, open_items_prev, config)
    
    assert len(items) == 2
    # 2025 fee first, then 2026 fee
    assert items[0]["year"] == 2025
    assert items[1]["year"] == 2026
    
    print("test_create_open_items_mixed: PASS")


if __name__ == "__main__":
    test_round_half_up()
    test_create_open_items_empty()
    test_create_open_items_from_prev()
    test_create_open_items_from_fees()
    test_create_open_items_sorting()
    test_compute_owed_basic()
    test_compute_owed_sorting()
    test_create_open_items_mixed()
    print("\nAll T06 tests passed!")
