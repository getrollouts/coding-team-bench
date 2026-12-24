"""Tests for T08: Payment allocation, credits, and returns."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.data_types import (
    OpenItem, Allocation, Credit, BankLine, MatchResult
)
from clubadmin.allocation import allocate_payments, _round2
from clubadmin.returns import process_returns


def make_open_item(member_id, year, kind, date, amount_original, amount_open):
    return OpenItem(
        member_id=member_id, year=year, kind=kind,
        date=date, amount_original=amount_original,
        amount_open=amount_open,
    )


def make_credit(member_id, amount):
    return Credit(member_id=member_id, amount=amount)


def make_bank_line(booking_id, date, amount, sender, sender_iban, reference, is_return=False):
    return BankLine(
        booking_id=booking_id, date=date, amount=amount,
        sender=sender, sender_iban=sender_iban, reference=reference,
        is_return=is_return,
    )


def make_match_result(booking_id, matched_member_id, rule_applied, member_ids, allocation):
    return MatchResult(
        booking_id=booking_id, matched_member_id=matched_member_id,
        rule_applied=rule_applied, member_ids=member_ids,
        allocation=allocation,
    )


class TestAllocatePayments:
    """Tests for allocate_payments function."""

    def test_single_payment(self):
        """Test R-40 single member payment."""
        items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 100.0, 100.0)]
        mr = make_match_result('B001', 'M0001', 'R-40', [], [])
        bl = make_bank_line('B001', '2026-01-01', 100.0, 'Test', '', 'M0001')
        
        allocs, items, credits = allocate_payments(
            [mr], items, [], [bl], {}, []
        )
        
        assert len(allocs) == 1
        assert allocs[0].booking_id == 'B001'
        assert allocs[0].member_id == 'M0001'
        assert allocs[0].amount == 100.0
        assert allocs[0].rule == 'R-40'
        assert items[0].amount_open == 0.0

    def test_partial_payment(self):
        """Test payment less than open item."""
        items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 100.0, 100.0)]
        mr = make_match_result('B001', 'M0001', 'R-40', [], [])
        bl = make_bank_line('B001', '2026-01-01', 60.0, 'Test', '', 'M0001')
        
        allocs, items, credits = allocate_payments(
            [mr], items, [], [bl], {}, []
        )
        
        assert len(allocs) == 1
        assert allocs[0].amount == 60.0
        assert items[0].amount_open == 40.0

    def test_payment_excess_becomes_credit(self):
        """Test that payment excess becomes a credit allocation."""
        items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 60.0, 60.0)]
        mr = make_match_result('B001', 'M0001', 'R-40', [], [])
        bl = make_bank_line('B001', '2026-01-01', 100.0, 'Test', '', 'M0001')
        
        allocs, items, credits = allocate_payments(
            [mr], items, [], [bl], {}, []
        )
        
        assert len(allocs) == 2
        assert allocs[0].amount == 60.0  # fee
        assert allocs[1].amount == 40.0  # credit
        assert allocs[1].kind == 'credit'
        assert credits[0].amount == 40.0

    def test_r47_credit_usage(self):
        """Test R-47 credit usage."""
        items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 100.0, 100.0)]
        credits_prev = [make_credit('M0001', 30.0)]
        
        allocs, items, credits = allocate_payments(
            [], items, credits_prev, [], {}, []
        )
        
        # R-47 allocation
        r47_allocs = [a for a in allocs if a.rule == 'R-47']
        assert len(r47_allocs) == 1
        assert r47_allocs[0].amount == 30.0
        assert items[0].amount_open == 70.0
        # No remaining credits
        assert len(credits) == 0

    def test_r41_family_payment(self):
        """Test R-41 family payment."""
        items = [
            make_open_item('M0001', 2026, 'fee', '2026-01-01', 50.0, 50.0),
            make_open_item('M0002', 2026, 'fee', '2026-01-01', 50.0, 50.0),
        ]
        mr = make_match_result('B001', 'M0001', 'R-41', ['M0001', 'M0002'], [])
        bl = make_bank_line('B001', '2026-01-01', 100.0, 'Family', '', 'familie test')
        
        allocs, items, credits = allocate_payments(
            [mr], items, [], [bl], {}, []
        )
        
        r41_allocs = [a for a in allocs if a.rule == 'R-41']
        assert len(r41_allocs) == 2
        assert items[0].amount_open == 0.0
        assert items[1].amount_open == 0.0


class TestProcessReturns:
    """Tests for process_returns function."""

    def test_simple_return(self):
        """Test simple return reversal."""
        items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 100.0, 100.0)]
        allocs = [Allocation(
            booking_id='B001', date='2026-01-01', member_id='M0001',
            year=2026, kind='fee', amount=100.0, rule='R-40'
        )]
        credits = []
        
        return_bl = make_bank_line(
            'B002', '2026-01-02', -100.0, 'Test', '', 'RETURN B001', is_return=True
        )
        
        items, allocs, credits, _ = process_returns(
            [return_bl], items, allocs, credits, {'return_fee': 5.0}
        )
        
        # Open item should be restored
        assert items[0].amount_open == 100.0
        # Allocation should be removed
        assert len(allocs) == 0
        # Return fee should be added
        return_fee_items = [i for i in items if i.kind == 'return_fee']
        assert len(return_fee_items) == 1
        assert return_fee_items[0].amount_open == 5.0


class TestRoundAmount:
    """Tests for _round2 function."""

    def test_round_half_up(self):
        assert _round2(0.005) == 0.01
        assert _round2(0.015) == 0.02
        assert _round2(0.025) == 0.03

    def test_round_down(self):
        assert _round2(0.004) == 0.0
        assert _round2(0.014) == 0.01

    def test_round_up(self):
        assert _round2(0.006) == 0.01
        assert _round2(0.016) == 0.02


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
