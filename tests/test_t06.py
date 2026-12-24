"""Tests for credit usage (T06 - R-47)."""
import unittest
from decimal import Decimal
from clubadmin.data_types import OpenItem
from clubadmin import payments as payments_mod


class TestUseCreditsBeforeBank(unittest.TestCase):
    """Tests for R-47: Use credits before bank."""

    def test_basic_credit_usage(self):
        """Credits are used to pay open items before bank."""
        items = [
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("120.00")),
        ]
        credits = [
            {"member_id": "M0001", "amount": "50.00"},
        ]
        result_items, result_allocs = payments_mod.use_credits_before_bank(
            credits, items, 2026
        )
        self.assertEqual(len(result_allocs), 1)
        self.assertEqual(result_allocs[0]["member_id"], "M0001")
        self.assertEqual(result_allocs[0]["amount"], Decimal("50.00"))
        self.assertEqual(result_allocs[0]["rule"], "R-47")
        self.assertEqual(result_allocs[0]["date"], "2026-01-01")
        self.assertEqual(result_items[0].amount_open, Decimal("70.00"))

    def test_credit_fully_pays_item(self):
        """If credit >= item amount, the item is fully paid."""
        items = [
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("120.00")),
        ]
        credits = [
            {"member_id": "M0001", "amount": "150.00"},
        ]
        result_items, result_allocs = payments_mod.use_credits_before_bank(
            credits, items, 2026
        )
        self.assertEqual(len(result_allocs), 1)
        self.assertEqual(result_allocs[0]["amount"], Decimal("120.00"))
        self.assertEqual(result_items[0].amount_open, Decimal("0.00"))
        # Remaining credit should be 30.00 but not used on other items

    def test_credit_spreads_across_items(self):
        """Credit is spread across multiple items in R-30 order."""
        items = [
            OpenItem(member_id="M0001", year=2024, kind="fee", date="2024-01-01",
                     amount_original=Decimal("10.00"), amount_open=Decimal("10.00")),
            OpenItem(member_id="M0001", year=2025, kind="event", date="2025-01-01",
                     amount_original=Decimal("50.00"), amount_open=Decimal("50.00")),
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("120.00")),
        ]
        credits = [
            {"member_id": "M0001", "amount": "60.00"},
        ]
        result_items, result_allocs = payments_mod.use_credits_before_bank(
            credits, items, 2026
        )
        # Should use 10.00 on 2024 fee, 50.00 on 2025 event
        self.assertEqual(len(result_allocs), 2)
        self.assertEqual(result_allocs[0]["amount"], Decimal("10.00"))
        self.assertEqual(result_allocs[0]["item_year"], 2024)
        self.assertEqual(result_allocs[1]["amount"], Decimal("50.00"))
        self.assertEqual(result_allocs[1]["item_year"], 2025)
        self.assertEqual(result_items[0].amount_open, Decimal("0.00"))
        self.assertEqual(result_items[1].amount_open, Decimal("0.00"))
        self.assertEqual(result_items[2].amount_open, Decimal("120.00"))

    def test_no_credits(self):
        """If no credits, no allocations are created."""
        items = [
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("120.00")),
        ]
        credits = []
        result_items, result_allocs = payments_mod.use_credits_before_bank(
            credits, items, 2026
        )
        self.assertEqual(len(result_allocs), 0)
        self.assertEqual(result_items[0].amount_open, Decimal("120.00"))

    def test_credit_for_unknown_member(self):
        """Credits for members without open items are not used."""
        items = [
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("120.00")),
        ]
        credits = [
            {"member_id": "M9999", "amount": "50.00"},
        ]
        result_items, result_allocs = payments_mod.use_credits_before_bank(
            credits, items, 2026
        )
        self.assertEqual(len(result_allocs), 0)

    def test_sorting_of_allocations(self):
        """Allocations are sorted by member_id."""
        items = [
            OpenItem(member_id="M0002", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("120.00")),
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("120.00")),
        ]
        credits = [
            {"member_id": "M0002", "amount": "10.00"},
            {"member_id": "M0001", "amount": "20.00"},
        ]
        result_items, result_allocs = payments_mod.use_credits_before_bank(
            credits, items, 2026
        )
        self.assertEqual(result_allocs[0]["member_id"], "M0001")
        self.assertEqual(result_allocs[1]["member_id"], "M0002")


class TestUseCreditsAfterBank(unittest.TestCase):
    """Tests for R-47: Use credits after bank."""

    def test_basic_credit_usage(self):
        """Credits are used to pay open items after bank."""
        # Set up module-level allocations with credit from bank
        payments_mod._current_allocations = [
            {"booking_id": "B001", "date": "2026-06-01", "member_id": "M0001",
             "item_year": 2026, "item_kind": "credit", "rule": "R-40",
             "amount": "30.00"},
        ]

        items = [
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("120.00")),
        ]
        credits = [
            {"member_id": "M0001", "amount": "20.00"},
        ]
        # Initialize _current_credits
        payments_mod._current_credits = {}
        for c in credits:
            mid = c["member_id"]
            payments_mod._current_credits[mid] = Decimal(str(c["amount"]))

        result_items, result_allocs = payments_mod.use_credits_after_bank(
            credits, items, "2026-12-15"
        )
        # Total credits = 20 (initial) + 30 (from bank) = 50
        # Should use 50.00 on the fee item
        self.assertEqual(len(result_allocs), 1)
        self.assertEqual(result_allocs[0]["amount"], Decimal("50.00"))
        self.assertEqual(result_allocs[0]["date"], "2026-12-15")
        self.assertEqual(result_items[0].amount_open, Decimal("70.00"))

    def test_no_credits_after_bank(self):
        """If no credits remain, no allocations are created."""
        payments_mod._current_allocations = []
        payments_mod._current_credits = {}

        items = [
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("120.00")),
        ]
        credits = []
        result_items, result_allocs = payments_mod.use_credits_after_bank(
            credits, items, "2026-12-15"
        )
        self.assertEqual(len(result_allocs), 0)


class TestComputeCurrentCredits(unittest.TestCase):
    """Tests for compute_current_credits helper."""

    def test_credits_after_usage(self):
        """Credits are reduced by R-47 usage."""
        credits = [
            {"member_id": "M0001", "amount": "100.00"},
        ]
        allocations = [
            {"rule": "R-47", "item_kind": "fee", "member_id": "M0001", "amount": "50.00"},
        ]
        result = payments_mod.compute_current_credits(credits, allocations)
        self.assertEqual(result["M0001"], Decimal("50.00"))

    def test_credits_added_from_bank(self):
        """Credits are increased by bank credit allocations."""
        credits = [
            {"member_id": "M0001", "amount": "20.00"},
        ]
        allocations = [
            {"rule": "R-40", "item_kind": "credit", "member_id": "M0001", "amount": "30.00"},
        ]
        result = payments_mod.compute_current_credits(credits, allocations)
        self.assertEqual(result["M0001"], Decimal("50.00"))

    def test_credits_net_calculation(self):
        """Credits account for both usage and additions."""
        credits = [
            {"member_id": "M0001", "amount": "100.00"},
        ]
        allocations = [
            {"rule": "R-47", "item_kind": "fee", "member_id": "M0001", "amount": "50.00"},
            {"rule": "R-40", "item_kind": "credit", "member_id": "M0001", "amount": "30.00"},
            {"rule": "R-47", "item_kind": "fee", "member_id": "M0001", "amount": "20.00"},
        ]
        result = payments_mod.compute_current_credits(credits, allocations)
        # 100 - 50 + 30 - 20 = 60
        self.assertEqual(result["M0001"], Decimal("60.00"))


class TestProducePaymentOutputs(unittest.TestCase):
    """Tests for produce_payment_outputs."""

    def test_credits_output(self):
        """Credits output shows remaining credits."""
        allocations = [
            {"rule": "R-47", "item_kind": "fee", "member_id": "M0001", "amount": "50.00"},
            {"rule": "R-40", "item_kind": "credit", "member_id": "M0001", "amount": "30.00"},
        ]
        open_items = [
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("70.00")),
        ]
        credits = [
            {"member_id": "M0001", "amount": "100.00"},
        ]
        alloc_out, credits_out, owed_out, items_out = payments_mod.produce_payment_outputs(
            allocations, open_items, credits
        )
        self.assertEqual(len(credits_out), 1)
        self.assertEqual(credits_out[0]["member_id"], "M0001")
        self.assertEqual(credits_out[0]["amount"], Decimal("10.00"))

    def test_owed_output(self):
        """Owed output shows members with open items."""
        allocations = []
        open_items = [
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("70.00")),
            OpenItem(member_id="M0002", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("0.00")),
        ]
        credits = []
        alloc_out, credits_out, owed_out, items_out = payments_mod.produce_payment_outputs(
            allocations, open_items, credits
        )
        self.assertEqual(len(owed_out), 1)
        self.assertEqual(owed_out[0]["member_id"], "M0001")
        self.assertEqual(owed_out[0]["amount"], Decimal("70.00"))

    def test_open_items_output(self):
        """Open items output only includes items with amount_open > 0."""
        allocations = []
        open_items = [
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("120.00"), amount_open=Decimal("70.00")),
            OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                     amount_original=Decimal("50.00"), amount_open=Decimal("0.00")),
        ]
        credits = []
        alloc_out, credits_out, owed_out, items_out = payments_mod.produce_payment_outputs(
            allocations, open_items, credits
        )
        self.assertEqual(len(items_out), 1)
        self.assertEqual(items_out[0].amount_open, Decimal("70.00"))


def run():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestUseCreditsBeforeBank))
    suite.addTests(loader.loadTestsFromTestCase(TestUseCreditsAfterBank))
    suite.addTests(loader.loadTestsFromTestCase(TestComputeCurrentCredits))
    suite.addTests(loader.loadTestsFromTestCase(TestProducePaymentOutputs))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result


if __name__ == "__main__":
    run()
