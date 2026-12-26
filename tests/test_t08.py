"""Tests for T08: Payment matching (R-40 to R-45)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.payments import (
    _extract_member_ids_from_reference,
    _levenshtein_distance,
    _try_iban_match,
    _try_name_match,
    match_payment,
    _allocate_payment_to_items,
    compute_allocations,
    compute_credits,
    round_half_up,
)
from clubadmin.members import normalize_name
from decimal import Decimal


def _make_member(member_id, first_name, last_name, birth_date, street, zip_code,
                 city, email, iban, family_id, status, joined, left):
    return {
        'member_id': member_id,
        'first_name': first_name,
        'last_name': last_name,
        'birth_date': birth_date,
        'street': street,
        'zip': zip_code,
        'city': city,
        'email': email,
        'iban': iban,
        'family_id': family_id,
        'status': status,
        'joined': joined,
        'left': left,
    }


def _make_open_item(member_id, year, kind, amount_original, amount_open):
    return {
        'member_id': member_id,
        'year': year,
        'kind': kind,
        'amount_original': amount_original,
        'amount_open': amount_open,
    }


def test_extract_member_ids_from_reference_single():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    members_by_id = {m['member_id']: m for m in members}
    
    result = _extract_member_ids_from_reference('Beitrag M0001', members_by_id)
    assert result == ['M0001'], f'Expected [M0001], got {result}'


def test_extract_member_ids_from_reference_multiple():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
        _make_member('M0003', 'Charlie', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    members_by_id = {m['member_id']: m for m in members}
    
    result = _extract_member_ids_from_reference('Beitraege M0001 und M0002', members_by_id)
    assert result == ['M0001', 'M0002'], f'Expected [M0001, M0002], got {result}'


def test_extract_member_ids_from_reference_with_dash():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    members_by_id = {m['member_id']: m for m in members}
    
    result = _extract_member_ids_from_reference('M-0001 und M-0002', members_by_id)
    assert result == ['M0001', 'M0002'], f'Expected [M0001, M0002], got {result}'


def test_extract_member_ids_from_reference_space():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    members_by_id = {m['member_id']: m for m in members}
    
    result = _extract_member_ids_from_reference('M 0001', members_by_id)
    assert result == ['M0001'], f'Expected [M0001], got {result}'


def test_extract_member_ids_from_reference_unknown():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    members_by_id = {m['member_id']: m for m in members}
    
    result = _extract_member_ids_from_reference('Beitrag M9999', members_by_id)
    assert result == [], f'Expected [], got {result}'


def test_extract_member_ids_from_reference_no_member_ids():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    members_by_id = {m['member_id']: m for m in members}
    
    result = _extract_member_ids_from_reference('Beitrag', members_by_id)
    assert result == [], f'Expected [], got {result}'


def test_levenshtein_distance_basic():
    assert _levenshtein_distance('kitten', 'sitting') == 3
    assert _levenshtein_distance('abc', 'abc') == 0
    assert _levenshtein_distance('', 'abc') == 3
    assert _levenshtein_distance('abc', '') == 3


def test_levenshtein_distance_within_threshold():
    assert _levenshtein_distance('meire', 'meier') <= 2
    assert _levenshtein_distance('quirin', 'quirin') == 0


def test_normalize_name():
    assert normalize_name('  Alice  TEST  ') == 'alice test'
    assert normalize_name('') == ''


def test_try_iban_match():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH11111111111111111', '', '', '', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', 'CH22222222222222222', '', '', '', ''),
    ]
    
    # Exact match
    bank_line = {'sender_iban': 'CH11111111111111111'}
    result = _try_iban_match(bank_line, members)
    assert result == 'M0001', f'Expected M0001, got {result}'
    
    # No match
    bank_line = {'sender_iban': 'CH99999999999999999'}
    result = _try_iban_match(bank_line, members)
    assert result is None, f'Expected None, got {result}'


def test_try_iban_match_whitespace():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH11 11 11 11 11 11 11 11 11', '', '', '', ''),
    ]
    
    bank_line = {'sender_iban': 'CH11 11 11 11 11 11 11 11 11'}
    result = _try_iban_match(bank_line, members)
    assert result == 'M0001', f'Expected M0001, got {result}'


def test_try_name_match_exact():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {'sender': 'Alice Test'}
    result = _try_name_match(bank_line, members)
    assert result == 'M0001', f'Expected M0001, got {result}'


def test_try_name_match_typo():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {'sender': 'Alic Test'}  # typo: one letter missing
    result = _try_name_match(bank_line, members)
    assert result == 'M0001', f'Expected M0001, got {result}'


def test_try_name_match_no_match():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {'sender': 'Nobody'}
    result = _try_name_match(bank_line, members)
    assert result is None, f'Expected None, got {result}'


def test_try_name_match_multiple_matches():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
        _make_member('M0002', 'Alice', 'Other', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {'sender': 'Alice Test'}
    result = _try_name_match(bank_line, members)
    assert result == 'M0001', f'Expected M0001, got {result}'


def test_match_payment_r40():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '60.00',
        'sender': '',
        'sender_iban': '',
        'reference': 'Beitrag M0001',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['rule'] == 'R-40'
    assert matches[0]['member_id'] == 'M0001'


def test_match_payment_r45():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '120.00',
        'sender': '',
        'sender_iban': '',
        'reference': 'Beitraege M0001 und M0002',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['rule'] == 'R-45'
    assert matches[0]['member_id'] == 'M0001,M0002'


def test_match_payment_no_match():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '60.00',
        'sender': '',
        'sender_iban': '',
        'reference': 'Beitrag',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['reason'] == 'no_match'


def test_allocate_payment_to_items():
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 60.0, 60.0),
    ]
    
    items, allocs, rem = _allocate_payment_to_items(
        open_items, 'M0001', 60.0, 'B001', '2026-01-01', 'R-40', 2026
    )
    
    assert len(allocs) == 1
    assert allocs[0]['member_id'] == 'M0001'
    assert allocs[0]['amount'] == 60.0
    assert rem == 0.0


def test_allocate_payment_to_items_partial():
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 60.0, 60.0),
    ]
    
    items, allocs, rem = _allocate_payment_to_items(
        open_items, 'M0001', 40.0, 'B001', '2026-01-01', 'R-40', 2026
    )
    
    assert len(allocs) == 1
    assert allocs[0]['amount'] == 40.0
    # rem is 0 because the item was not fully consumed
    assert rem == 0.0


def test_allocate_payment_to_items_excess_credit():
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 60.0, 60.0),
    ]
    
    items, allocs, rem = _allocate_payment_to_items(
        open_items, 'M0001', 80.0, 'B001', '2026-01-01', 'R-40', 2026
    )
    
    assert len(allocs) == 1  # only 60 fee in allocs
    assert allocs[0]['amount'] == 60.0
    # excess 20.0 is returned as remaining
    assert rem == 20.0


def test_allocate_payments_to_items():
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 60.0, 60.0),
        _make_open_item('M0001', 2025, 'fee', 40.0, 40.0),
    ]
    
    items, allocs, rem = _allocate_payment_to_items(
        open_items, 'M0001', 80.0, 'B001', '2026-01-01', 'R-40', 2026
    )
    
    # Should allocate 60 to 2026 fee first, then 20 to 2025 fee
    assert len(allocs) == 2
    assert allocs[0]['item_year'] == 2026
    assert allocs[1]['item_year'] == 2025


def test_round_half_up():
    from clubadmin.rounding import round_half_up as rhup
    assert rhup(0.5) == 0.50
    assert rhup(1.5) == 1.50
    assert rhup(2.5) == 2.50
    assert rhup(0.005) == 0.01
    assert rhup(10.555) == 10.56


def test_match_payment_r42_iban():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH11111111111111111', '', '', '', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', 'CH22222222222222222', '', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '60.00',
        'sender': '',
        'sender_iban': 'CH11111111111111111',
        'reference': 'Beitrag',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['rule'] == 'R-42'
    assert matches[0]['member_id'] == 'M0001'


def test_match_payment_r43_name():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '60.00',
        'sender': 'Alice Test',
        'sender_iban': '',
        'reference': 'Beitrag',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['rule'] == 'R-43'
    assert matches[0]['member_id'] == 'M0001'


def test_match_payment_r41_family():
    members = [
        _make_member('M0001', 'Alice', 'Weber', '1990-01-01', '', '', '', '', '', 'F001', '', '', ''),
        _make_member('M0002', 'Bob', 'Weber', '1990-01-01', '', '', '', '', '', 'F001', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '120.00',
        'sender': '',
        'sender_iban': '',
        'reference': 'Familie Weber Beitrag',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['rule'] == 'R-41'
    assert 'M0001' in matches[0]['member_id']
    assert 'M0002' in matches[0]['member_id']


def test_match_payment_priority_r40_over_r43():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    # Reference contains member ID, so R-40 should take priority
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '60.00',
        'sender': 'Alice Test',
        'sender_iban': '',
        'reference': 'Beitrag M0001',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['rule'] == 'R-40'


def test_match_payment_r40_with_dash():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '60.00',
        'sender': '',
        'sender_iban': '',
        'reference': 'Beitrag M-0001',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['rule'] == 'R-40'
    assert matches[0]['member_id'] == 'M0001'


def test_match_payment_r40_with_space():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '60.00',
        'sender': '',
        'sender_iban': '',
        'reference': 'Beitrag M 0001',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['rule'] == 'R-40'
    assert matches[0]['member_id'] == 'M0001'


def test_match_payment_r45_proportional():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '100.00',
        'sender': '',
        'sender_iban': '',
        'reference': 'Beitraege M0001 und M0002',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['rule'] == 'R-45'
    assert matches[0]['member_id'] == 'M0001,M0002'
    assert matches[0]['amount'] == 100.0


def test_match_payment_unmatched_no_match():
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', '', '', ''),
    ]
    
    bank_line = {
        'booking_id': 'B001',
        'date': '2026-01-01',
        'amount': '60.00',
        'sender': '',
        'sender_iban': '',
        'reference': 'Unbekannt',
    }
    
    matches = match_payment(bank_line, members, [], {}, members)
    assert len(matches) == 1
    assert matches[0]['reason'] == 'no_match'


def test_compute_allocations():
    allocations = [
        {'booking_id': 'B001', 'date': '2026-01-01', 'member_id': 'M0001',
         'rule': 'R-40', 'item_year': 2026, 'item_kind': 'fee', 'amount': Decimal('60.00')},
    ]
    
    result = compute_allocations(allocations)
    assert len(result) == 1
    assert result[0]['booking_id'] == 'B001'
    assert result[0]['member_id'] == 'M0001'
    assert result[0]['rule'] == 'R-40'
    assert result[0]['amount'] == '60.00'



def test_compute_credits():
    credits = {'M0001': Decimal('10.00'), 'M0002': Decimal('20.00')}
    result = compute_credits(credits)
    
    assert len(result) == 2
    assert any(r['member_id'] == 'M0001' and r['amount'] == '10.00' for r in result)
    assert any(r['member_id'] == 'M0002' and r['amount'] == '20.00' for r in result)


def main():
    tests = [
        test_extract_member_ids_from_reference_single,
        test_extract_member_ids_from_reference_multiple,
        test_extract_member_ids_from_reference_with_dash,
        test_extract_member_ids_from_reference_space,
        test_extract_member_ids_from_reference_unknown,
        test_extract_member_ids_from_reference_no_member_ids,
        test_levenshtein_distance_basic,
        test_levenshtein_distance_within_threshold,
        test_normalize_name,
        test_try_iban_match,
        test_try_iban_match_whitespace,
        test_try_name_match_exact,
        test_try_name_match_typo,
        test_try_name_match_no_match,
        test_try_name_match_multiple_matches,
        test_match_payment_r40,
        test_match_payment_r45,
        test_match_payment_no_match,
        test_allocate_payment_to_items,
        test_allocate_payment_to_items_partial,
        test_allocate_payment_to_items_excess_credit,
        test_allocate_payments_to_items,
        test_round_half_up,
        test_match_payment_r42_iban,
        test_match_payment_r43_name,
        test_match_payment_r41_family,
        test_match_payment_priority_r40_over_r43,
        test_match_payment_r40_with_dash,
        test_match_payment_r40_with_space,
        test_match_payment_r45_proportional,
        test_match_payment_unmatched_no_match,
        test_compute_allocations,
        test_compute_credits,
    ]
    
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print('PASS ' + test.__name__)
            passed += 1
        except Exception as e:
            print('FAIL ' + test.__name__ + ': ' + str(e))
            failed += 1
    
    print('\nRESULT passed=' + str(passed) + ' failed=' + str(failed))
    return failed == 0


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
