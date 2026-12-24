"""Tests for T05: Open items management."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.data_types import OpenItem, Credit


def make_open_item(member_id, year, kind, date, amount_original, amount_open):
    return OpenItem(
        member_id=member_id,
        year=year,
        kind=kind,
        date=date,
        amount_original=amount_original,
        amount_open=amount_open,
    )


def make_credit(member_id, amount):
    return Credit(
        member_id=member_id,
        amount=amount,
    )


class TestCreateOpenItemsBasic:
    """Basic tests for create_open_items."""

    def test_empty_input(self):
        """Test with no input data."""
        from clubadmin.open_items import create_open_items
        result = create_open_items([], [], [], [], 2026)
        assert result == []

    def test_previous_items_only(self):
        """Test with only previous items."""
        from clubadmin.open_items import create_open_items
        prev_items = [
            make_open_item("M0001", 2025, "fee", "2025-01-01", 100.00, 100.00),
            make_open_item("M0002", 2024, "event", "2024-01-01", 50.00, 50.00),
        ]
        result = create_open_items([], [], prev_items, [], 2026)
        assert len(result) == 2
        assert result[0].member_id == "M0002"  # older year first
        assert result[0].year == 2024
        assert result[1].member_id == "M0001"
        assert result[1].year == 2025

    def test_fees_only(self):
        """Test with only current year fees."""
        from clubadmin.open_items import create_open_items
        fees = [
            {"member_id": "M0001", "year": 2026, "fee": 120.00},
            {"member_id": "M0002", "year": 2026, "fee": 80.00},
        ]
        members = [
            {"member_id": "M0001", "joined": "2020-01-01"},
            {"member_id": "M0002", "joined": "2020-01-01"},
        ]
        result = create_open_items(members, fees, [], [], 2026)
        assert len(result) == 2
        # Both should be dated 2026-01-01 since joined is before
        assert result[0].date == "2026-01-01"
        assert result[0].kind == "fee"
        assert result[1].date == "2026-01-01"

    def test_fee_with_later_join_date(self):
        """Test that fee item date is join date if later than 01-01."""
        from clubadmin.open_items import create_open_items
        fees = [
            {"member_id": "M0001", "year": 2026, "fee": 120.00},
        ]
        members = [
            {"member_id": "M0001", "joined": "2026-07-15"},
        ]
        result = create_open_items(members, fees, [], [], 2026)
        assert len(result) == 1
        assert result[0].date == "2026-07-15"


class TestR30Ordering:
    """Tests for R-30 ordering."""

    def test_ordering_within_year(self):
        """Test that within a year, fee comes before event, return_fee, reminder_fee."""
        from clubadmin.open_items import create_open_items
        items = [
            make_open_item("M0001", 2026, "reminder_fee", "2026-01-01", 10.00, 10.00),
            make_open_item("M0001", 2026, "fee", "2026-01-01", 100.00, 100.00),
            make_open_item("M0001", 2026, "event", "2026-01-01", 50.00, 50.00),
            make_open_item("M0001", 2026, "return_fee", "2026-01-01", 5.00, 5.00),
        ]
        result = create_open_items([], [], items, [], 2026)
        assert result[0].kind == "fee"
        assert result[1].kind == "event"
        assert result[2].kind == "return_fee"
        assert result[3].kind == "reminder_fee"

    def test_ordering_by_year(self):
        """Test that older years come first."""
        from clubadmin.open_items import create_open_items
        items = [
            make_open_item("M0001", 2026, "fee", "2026-01-01", 100.00, 100.00),
            make_open_item("M0001", 2024, "fee", "2024-01-01", 50.00, 50.00),
            make_open_item("M0001", 2025, "fee", "2025-01-01", 75.00, 75.00),
        ]
        result = create_open_items([], [], items, [], 2026)
        assert result[0].year == 2024
        assert result[1].year == 2025
        assert result[2].year == 2026

    def test_ordering_by_date_within_same_kind(self):
        """Test that within same year and kind, earlier dates come first."""
        from clubadmin.open_items import create_open_items
        items = [
            make_open_item("M0001", 2026, "fee", "2026-06-01", 100.00, 100.00),
            make_open_item("M0001", 2026, "fee", "2026-01-01", 50.00, 50.00),
        ]
        result = create_open_items([], [], items, [], 2026)
        assert result[0].date == "2026-01-01"
        assert result[1].date == "2026-06-01"


class TestCredits:
    """Tests for credit application (R-47)."""

    def test_credit_reduces_open_amount(self):
        """Test that credits do NOT reduce amount_open in create_open_items.
        Credits are consumed in allocate_payments (R-47), not here."""
        from clubadmin.open_items import create_open_items
        prev_items = [
            make_open_item("M0001", 2026, "fee", "2026-01-01", 120.00, 120.00),
        ]
        credits = [make_credit("M0001", 20.00)]
        result = create_open_items([], [], prev_items, credits, 2026)
        assert len(result) == 1
        assert result[0].amount_open == 120.00  # Credits not consumed here

    def test_credit_applied_to_oldest_item_first(self):
        """Test that credits do NOT reduce amount_open in create_open_items.
        Credits are consumed in allocate_payments (R-47), not here."""
        from clubadmin.open_items import create_open_items
        prev_items = [
            make_open_item("M0001", 2025, "fee", "2025-01-01", 100.00, 100.00),
            make_open_item("M0001", 2026, "fee", "2026-01-01", 120.00, 120.00),
        ]
        credits = [make_credit("M0001", 50.00)]
        result = create_open_items([], [], prev_items, credits, 2026)
        assert result[0].amount_open == 100.00  # 2025 item unchanged
        assert result[1].amount_open == 120.00  # 2026 item unchanged

    def test_credit_larger_than_open_amount(self):
        """Test that credits do NOT reduce amount_open in create_open_items.
        Credits are consumed in allocate_payments (R-47), not here."""
        from clubadmin.open_items import create_open_items
        prev_items = [
            make_open_item("M0001", 2026, "fee", "2026-01-01", 50.00, 50.00),
        ]
        credits = [make_credit("M0001", 100.00)]
        result = create_open_items([], [], prev_items, credits, 2026)
        assert result[0].amount_open == 50.00  # Credits not consumed here

    def test_credit_across_multiple_items(self):
        """Test that credits do NOT reduce amount_open in create_open_items.
        Credits are consumed in allocate_payments (R-47), not here."""
        from clubadmin.open_items import create_open_items
        prev_items = [
            make_open_item("M0001", 2025, "fee", "2025-01-01", 30.00, 30.00),
            make_open_item("M0001", 2026, "fee", "2026-01-01", 50.00, 50.00),
        ]
        credits = [make_credit("M0001", 40.00)]
        result = create_open_items([], [], prev_items, credits, 2026)
        assert result[0].amount_open == 30.00  # 2025 item unchanged
        assert result[1].amount_open == 50.00  # 2026 item unchanged


class TestFeesFromFeesCSV:
    """Tests for creating fee items from fees.csv."""

    def test_only_fee_gt_0(self):
        """Test that only fees > 0 create open items."""
        from clubadmin.open_items import create_open_items
        fees = [
            {"member_id": "M0001", "year": 2026, "fee": 120.00},
            {"member_id": "M0002", "year": 2026, "fee": 0.00},
        ]
        members = [
            {"member_id": "M0001", "joined": "2020-01-01"},
            {"member_id": "M0002", "joined": "2020-01-01"},
        ]
        result = create_open_items(members, fees, [], [], 2026)
        assert len(result) == 1
        assert result[0].member_id == "M0001"

    def test_fee_kind_is_fee(self):
        """Test that fee items have kind 'fee'."""
        from clubadmin.open_items import create_open_items
        fees = [
            {"member_id": "M0001", "year": 2026, "fee": 120.00},
        ]
        members = [
            {"member_id": "M0001", "joined": "2020-01-01"},
        ]
        result = create_open_items(members, fees, [], [], 2026)
        assert result[0].kind == "fee"


class TestCombined:
    """Tests combining previous items, fees, and credits."""

    def test_previous_and_current_fees(self):
        """Test with both previous items and current fees."""
        from clubadmin.open_items import create_open_items
        prev_items = [
            make_open_item("M0001", 2025, "fee", "2025-01-01", 100.00, 100.00),
        ]
        fees = [
            {"member_id": "M0001", "year": 2026, "fee": 120.00},
        ]
        members = [
            {"member_id": "M0001", "joined": "2020-01-01"},
        ]
        result = create_open_items(members, fees, prev_items, [], 2026)
        assert len(result) == 2
        assert result[0].year == 2025  # older year first
        assert result[1].year == 2026

    def test_credit_applied_to_combined_items(self):
        """Test that credits do NOT reduce amount_open in create_open_items.
        Credits are consumed in allocate_payments (R-47), not here."""
        from clubadmin.open_items import create_open_items
        prev_items = [
            make_open_item("M0001", 2025, "fee", "2025-01-01", 100.00, 100.00),
        ]
        fees = [
            {"member_id": "M0001", "year": 2026, "fee": 120.00},
        ]
        members = [
            {"member_id": "M0001", "joined": "2020-01-01"},
        ]
        credits = [make_credit("M0001", 50.00)]
        result = create_open_items(members, fees, prev_items, credits, 2026)
        assert result[0].amount_open == 100.00  # 2025 item unchanged
        assert result[1].amount_open == 120.00  # 2026 item: 120


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
