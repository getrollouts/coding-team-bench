"""Tests for open items management (T05 - R-30)."""
import unittest
from decimal import Decimal
from clubadmin.data_types import OpenItem, FeeRecord, Member
from clubadmin import open_items as open_items_mod


class TestBuildOpenItems(unittest.TestCase):
    """Tests for R-30: Open items management."""

    def test_basic_fee_item(self):
        """A member with a fee gets a fee item dated 01-01 of the year."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        fee = FeeRecord(
            member_id="M0001", year=2026, class_h1="adult", class_h2="adult",
            fee_h1=Decimal("60.00"), fee_h2=Decimal("60.00"),
            discount=Decimal("0.00"), family_reduction=Decimal("0.00"),
            fee=Decimal("120.00")
        )
        items = open_items_mod.build_open_items([], [fee], [member])
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].member_id, "M0001")
        self.assertEqual(items[0].year, 2026)
        self.assertEqual(items[0].kind, "fee")
        self.assertEqual(items[0].date, "2026-01-01")
        self.assertEqual(items[0].amount_original, Decimal("120.00"))
        self.assertEqual(items[0].amount_open, Decimal("120.00"))

    def test_fee_item_with_late_join_date(self):
        """A fee item for a member who joined late uses the join date."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2026-05-09", left=""
        )
        fee = FeeRecord(
            member_id="M0001", year=2026, class_h1="", class_h2="adult",
            fee_h1=Decimal("0.00"), fee_h2=Decimal("60.00"),
            discount=Decimal("0.00"), family_reduction=Decimal("0.00"),
            fee=Decimal("60.00")
        )
        items = open_items_mod.build_open_items([], [fee], [member])
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].date, "2026-05-09")

    def test_fee_item_with_early_join_date(self):
        """A fee item for a member who joined early uses 01-01 of the year."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        fee = FeeRecord(
            member_id="M0001", year=2026, class_h1="adult", class_h2="adult",
            fee_h1=Decimal("60.00"), fee_h2=Decimal("60.00"),
            discount=Decimal("0.00"), family_reduction=Decimal("0.00"),
            fee=Decimal("120.00")
        )
        items = open_items_mod.build_open_items([], [fee], [member])
        self.assertEqual(items[0].date, "2026-01-01")

    def test_previous_year_open_items(self):
        """Items from open_items_prev.csv are included with correct amounts."""
        prev_items = [
            OpenItem(
                member_id="M0001", year=2024, kind="event",
                date="2024-01-01", amount_original=Decimal("120.00"),
                amount_open=Decimal("120.00")
            )
        ]
        items = open_items_mod.build_open_items(prev_items, [], [])
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].member_id, "M0001")
        self.assertEqual(items[0].year, 2024)
        self.assertEqual(items[0].kind, "event")
        self.assertEqual(items[0].date, "2024-01-01")
        self.assertEqual(items[0].amount_original, Decimal("120.00"))
        self.assertEqual(items[0].amount_open, Decimal("120.00"))

    def test_sorting_order(self):
        """Items are sorted per R-30: member_id, older year first, within year:
        fee, event, return_fee, reminder_fee; then by date."""
        prev_items = [
            OpenItem(
                member_id="M0001", year=2025, kind="event",
                date="2025-01-01", amount_original=Decimal("10.00"),
                amount_open=Decimal("10.00")
            ),
            OpenItem(
                member_id="M0001", year=2024, kind="event",
                date="2024-01-01", amount_original=Decimal("120.00"),
                amount_open=Decimal("120.00")
            ),
        ]
        fee = FeeRecord(
            member_id="M0001", year=2025, class_h1="adult", class_h2="adult",
            fee_h1=Decimal("60.00"), fee_h2=Decimal("60.00"),
            discount=Decimal("0.00"), family_reduction=Decimal("0.00"),
            fee=Decimal("120.00")
        )
        items = open_items_mod.build_open_items(prev_items, [fee], [])
        # Should be: 2024 event, 2025 fee, 2025 event
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0].year, 2024)
        self.assertEqual(items[0].kind, "event")
        self.assertEqual(items[1].year, 2025)
        self.assertEqual(items[1].kind, "fee")
        self.assertEqual(items[2].year, 2025)
        self.assertEqual(items[2].kind, "event")

    def test_no_fee_items_for_zero_fee(self):
        """Members with fee=0 don't get fee items."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="honorary", joined="2020-01-01", left=""
        )
        fee = FeeRecord(
            member_id="M0001", year=2026, class_h1="honorary", class_h2="honorary",
            fee_h1=Decimal("0.00"), fee_h2=Decimal("0.00"),
            discount=Decimal("0.00"), family_reduction=Decimal("0.00"),
            fee=Decimal("0.00")
        )
        items = open_items_mod.build_open_items([], [fee], [member])
        self.assertEqual(len(items), 0)

    def test_sorting_by_member_id(self):
        """Items are sorted by member_id first."""
        fee1 = FeeRecord(
            member_id="M0002", year=2026, class_h1="adult", class_h2="adult",
            fee_h1=Decimal("60.00"), fee_h2=Decimal("60.00"),
            discount=Decimal("0.00"), family_reduction=Decimal("0.00"),
            fee=Decimal("120.00")
        )
        fee2 = FeeRecord(
            member_id="M0001", year=2026, class_h1="adult", class_h2="adult",
            fee_h1=Decimal("60.00"), fee_h2=Decimal("60.00"),
            discount=Decimal("0.00"), family_reduction=Decimal("0.00"),
            fee=Decimal("120.00")
        )
        items = open_items_mod.build_open_items([], [fee1, fee2], [])
        self.assertEqual(items[0].member_id, "M0001")
        self.assertEqual(items[1].member_id, "M0002")

    def test_multiple_kinds_sorting(self):
        """Within the same year: fee, event, return_fee, reminder_fee."""
        prev_items = [
            OpenItem(
                member_id="M0001", year=2025, kind="reminder_fee",
                date="2025-01-01", amount_original=Decimal("10.00"),
                amount_open=Decimal("10.00")
            ),
            OpenItem(
                member_id="M0001", year=2025, kind="return_fee",
                date="2025-01-01", amount_original=Decimal("5.00"),
                amount_open=Decimal("5.00")
            ),
            OpenItem(
                member_id="M0001", year=2025, kind="event",
                date="2025-01-01", amount_original=Decimal("10.00"),
                amount_open=Decimal("10.00")
            ),
        ]
        fee = FeeRecord(
            member_id="M0001", year=2025, class_h1="adult", class_h2="adult",
            fee_h1=Decimal("60.00"), fee_h2=Decimal("60.00"),
            discount=Decimal("0.00"), family_reduction=Decimal("0.00"),
            fee=Decimal("120.00")
        )
        items = open_items_mod.build_open_items(prev_items, [fee], [])
        # Order: fee(0), event(1), return_fee(2), reminder_fee(3)
        self.assertEqual(items[0].kind, "fee")
        self.assertEqual(items[1].kind, "event")
        self.assertEqual(items[2].kind, "return_fee")
        self.assertEqual(items[3].kind, "reminder_fee")


class TestSortOpenItems(unittest.TestCase):
    """Tests for the sort_open_items helper."""

    def test_sort_reorders(self):
        """sort_open_items correctly reorders items."""
        items = [
            OpenItem(
                member_id="M0002", year=2025, kind="fee",
                date="2025-01-01", amount_original=Decimal("60.00"),
                amount_open=Decimal("60.00")
            ),
            OpenItem(
                member_id="M0001", year=2025, kind="fee",
                date="2025-01-01", amount_original=Decimal("60.00"),
                amount_open=Decimal("60.00")
            ),
        ]
        sorted_items = open_items_mod.sort_open_items(items)
        self.assertEqual(sorted_items[0].member_id, "M0001")
        self.assertEqual(sorted_items[1].member_id, "M0002")


class TestItemSortKey(unittest.TestCase):
    """Tests for _item_sort_key."""

    def test_fee_sorts_first(self):
        """fee has the lowest sort key."""
        self.assertEqual(open_items_mod._item_sort_key("fee"), 0)

    def test_event_sorts_second(self):
        """event sorts after fee."""
        self.assertEqual(open_items_mod._item_sort_key("event"), 1)

    def test_return_fee_sorts_third(self):
        """return_fee sorts after event."""
        self.assertEqual(open_items_mod._item_sort_key("return_fee"), 2)

    def test_reminder_fee_sorts_last(self):
        """reminder_fee has the highest sort key."""
        self.assertEqual(open_items_mod._item_sort_key("reminder_fee"), 3)


def run():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestBuildOpenItems))
    suite.addTests(loader.loadTestsFromTestCase(TestSortOpenItems))
    suite.addTests(loader.loadTestsFromTestCase(TestItemSortKey))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result


if __name__ == "__main__":
    run()
