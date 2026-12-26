"""Tests for T11ba: Direct debit - identify members to collect (R-81)."""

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


def test_r81_active_mandate_only():
    """R-81: Only members with active mandates are collected."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'revoked'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
        _make_owed('M0002', '80.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1
    assert collections[0]['member_id'] == 'M0001'


def test_r81_owed_amount_greater_than_zero():
    """R-81: Only members with owed amount > 0 are collected."""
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
        _make_owed('M0001', '120.00'),  # Positive - should be collected
        _make_owed('M0002', '0.00'),    # Zero - should NOT be collected
        _make_owed('M0003', '-5.00'),   # Negative - should NOT be collected
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1
    assert collections[0]['member_id'] == 'M0001'


def test_r81_returned_members_excluded():
    """R-81: Members who were returned in this run (R-48) are excluded."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
        _make_owed('M0002', '80.00'),
    ]
    returned_members = {'M0001'}  # M0001 was returned in this run
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config, returned_members)

    assert len(collections) == 1
    assert collections[0]['member_id'] == 'M0002'


def test_r81_no_returned_members():
    """R-81: When no members are returned, all eligible members are collected."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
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

    collections, _ = process_direct_debit(members, mandates, owed, [], config, set())

    assert len(collections) == 1
    assert collections[0]['member_id'] == 'M0001'


def test_r81_no_returned_members_default():
    """R-81: When returned_members is None, all eligible members are collected."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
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

    collections, _ = process_direct_debit(members, mandates, owed, [], config, None)

    assert len(collections) == 1
    assert collections[0]['member_id'] == 'M0001'


def test_r81_all_criteria_combined():
    """R-81: All three criteria must be met: active mandate, owed > 0, not returned."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', 'CH333', '', 'regular', '2020-01-01', ''),
        _make_member('M0004', 'Diana', 'Test', '1975-01-01', '', '', '', '', 'CH444', '', 'regular', '2020-01-01', ''),
        _make_member('M0005', 'Eve', 'Test', '1970-01-01', '', '', '', '', 'CH555', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),      # Active, owed > 0, not returned -> COLLECT
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),      # Active, owed > 0, returned -> EXCLUDE
        _make_mandate('MD0003', 'M0003', 'CH333', '2026-01-01', 'active'),      # Active, owed = 0 -> EXCLUDE
        _make_mandate('MD0004', 'M0004', 'CH444', '2026-01-01', 'revoked'),     # Not active -> EXCLUDE
        _make_mandate('MD0005', 'M0005', 'CH555', '2026-01-01', 'active'),      # Active, owed > 0, returned -> EXCLUDE
    ]
    owed = [
        _make_owed('M0001', '120.00'),  # Positive
        _make_owed('M0002', '80.00'),   # Positive
        _make_owed('M0003', '0.00'),    # Zero
        _make_owed('M0004', '60.00'),   # Positive (but mandate not active)
        _make_owed('M0005', '40.00'),   # Positive
    ]
    returned_members = {'M0002', 'M0005'}  # M0002 and M0005 were returned
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config, returned_members)

    assert len(collections) == 1
    assert collections[0]['member_id'] == 'M0001'
    assert collections[0]['amount'] == '120.00'


def test_r81_collection_amount_is_exact():
    """R-81: The collection amount is exactly the owed amount."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '123.45'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 1
    assert collections[0]['amount'] == '123.45'


def test_r81_member_not_in_owed_list():
    """R-81: Members with active mandates but not in owed.csv are not collected."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
    ]
    owed = []  # Empty owed list
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 0


def test_r81_multiple_owed_members_sorted():
    """R-81: Multiple members with active mandates and owed amounts are sorted by member_id."""
    members = [
        _make_member('M0005', 'Eve', 'Test', '1970-01-01', '', '', '', '', 'CH555', '', 'regular', '2020-01-01', ''),
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', 'CH333', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0005', 'M0005', 'CH555', '2026-01-01', 'active'),
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0003', 'M0003', 'CH333', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0005', '50.00'),
        _make_owed('M0001', '120.00'),
        _make_owed('M0003', '30.00'),
        _make_owed('M0002', '80.00'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'collection_date': '2027-01-15',
        'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
    }

    collections, _ = process_direct_debit(members, mandates, owed, [], config)

    assert len(collections) == 4
    assert collections[0]['member_id'] == 'M0001'
    assert collections[1]['member_id'] == 'M0002'
    assert collections[2]['member_id'] == 'M0003'
    assert collections[3]['member_id'] == 'M0005'


def test_r81_member_left_before_collection_excluded():
    """R-81: Members who left before collection_date are not collected (mandate not active)."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', '2026-06-30'),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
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


def test_r81_member_left_after_collection_included():
    """R-81: Members who left after collection_date can still be collected."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', '2027-06-30'),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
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
    assert collections[0]['member_id'] == 'M0001'


if __name__ == '__main__':
    import traceback
    tests = [
        test_r81_active_mandate_only,
        test_r81_owed_amount_greater_than_zero,
        test_r81_returned_members_excluded,
        test_r81_no_returned_members,
        test_r81_no_returned_members_default,
        test_r81_all_criteria_combined,
        test_r81_collection_amount_is_exact,
        test_r81_member_not_in_owed_list,
        test_r81_multiple_owed_members_sorted,
        test_r81_member_left_before_collection_excluded,
        test_r81_member_left_after_collection_included,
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
