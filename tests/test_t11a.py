"""Tests for T11a: Direct debit - identify active mandates (R-80)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.direct_debit import process_direct_debit, _is_mandate_active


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


def _make_mandate(mandate_id, member_id, iban, signed, status):
    return {
        'mandate_id': mandate_id,
        'member_id': member_id,
        'iban': iban,
        'signed': signed,
        'status': status,
    }


def _make_owed(member_id, amount):
    return {
        'member_id': member_id,
        'amount': amount,
    }


def test_r80_active_mandate_basic():
    """R-80: A mandate is active if status is 'active', signed <= today, and member not left before collection_date."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, pain008 = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1
    assert collections[0]['member_id'] == 'M0001'
    assert collections[0]['mandate_id'] == 'MD0001'
    assert collections[0]['sequence'] == 'FRST'
    assert collections[0]['amount'] == '120.00'


def test_r80_inactive_status():
    """R-80: A mandate with status != 'active' is not active."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'revoked'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 0


def test_r80_signed_future():
    """R-80: A mandate signed after today is not active."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2027-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 0


def test_r80_member_left_before_collection():
    """R-80: A mandate is not active if the member left before collection_date."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', '2026-06-30'),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '60.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 0


def test_r80_member_left_after_collection():
    """R-80: A mandate is active if the member left after collection_date."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', '2027-06-30'),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '60.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1


def test_r80_member_no_left():
    """R-80: A mandate is active if the member has not left."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1


def test_r80_latest_signed_date():
    """R-80: If a member has several mandates, select the one with the latest signed date."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2025-01-01', 'active'),
        _make_mandate('MD0002', 'M0001', 'CH222', '2026-06-01', 'active'),
        _make_mandate('MD0003', 'M0001', 'CH333', '2026-03-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1
    assert collections[0]['mandate_id'] == 'MD0002'  # latest signed date


def test_r80_highest_mandate_id_tiebreak():
    """R-80: If signed dates are equal, select the one with the highest mandate_id."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0003', 'M0001', 'CH222', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0001', 'CH333', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1
    assert collections[0]['mandate_id'] == 'MD0003'  # highest mandate_id


def test_r81_no_collection_if_zero_owed():
    """R-81: Members with no owed amount should not be collected."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = []  # No owed amount
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 0


def test_r81_collection_amount():
    """R-81: Collect for exactly the amount in owed."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '85.50'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1
    assert collections[0]['amount'] == '85.50'


def test_r82_sequence_frst():
    """R-82: FRST if the mandate has no line in collections_prev."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    collections_prev = []  # No previous collections
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, config)

    assert len(collections) == 1
    assert collections[0]['sequence'] == 'FRST'


def test_r82_sequence_rcur():
    """R-82: RCUR if the mandate has a line in collections_prev."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    collections_prev = [
        {'mandate_id': 'MD0001', 'date': '2026-01-15'},
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, config)

    assert len(collections) == 1
    assert collections[0]['sequence'] == 'RCUR'


def test_r80_multiple_members():
    """R-80/R-81: Multiple members with active mandates."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', 'CH333', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
        _make_mandate('MD0003', 'M0003', 'CH333', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
        _make_owed('M0002', '80.00'),
        _make_owed('M0003', '60.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 3
    # Should be sorted by member_id
    assert collections[0]['member_id'] == 'M0001'
    assert collections[1]['member_id'] == 'M0002'
    assert collections[2]['member_id'] == 'M0003'


def test_r80_empty_input():
    """Test with empty inputs."""
    collections, pain008 = process_direct_debit([], [], [], [], {})

    assert collections == []
    assert pain008 is None


def test_r80_signed_equal_today():
    """R-80: A mandate signed exactly on today is active."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-12-15', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1


def test_r80_left_equal_collection_date():
    """R-80: A member who left exactly on collection_date is still collectible."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', '2027-01-15'),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1


if __name__ == '__main__':
    import traceback
    tests = [
        test_r80_active_mandate_basic,
        test_r80_inactive_status,
        test_r80_signed_future,
        test_r80_member_left_before_collection,
        test_r80_member_left_after_collection,
        test_r80_member_no_left,
        test_r80_latest_signed_date,
        test_r80_highest_mandate_id_tiebreak,
        test_r81_no_collection_if_zero_owed,
        test_r81_collection_amount,
        test_r82_sequence_frst,
        test_r82_sequence_rcur,
        test_r80_multiple_members,
        test_r80_empty_input,
        test_r80_signed_equal_today,
        test_r80_left_equal_collection_date,
    ]
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1
    print(f"RESULT passed={len(tests) - failed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
