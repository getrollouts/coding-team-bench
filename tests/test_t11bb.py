"""Tests for T11bb: Direct debit - sequence type determination (R-82)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.direct_debit import process_direct_debit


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


CONFIG = {
    'year': 2026,
    'today': '2026-12-15',
    'collection_date': '2027-01-15',
    'creditor': {'name': 'SC Example', 'iban': 'CH93', 'creditor_id': 'CH12'},
}


def test_r82_frst_when_no_previous_collection():
    """R-82: Sequence type is FRST if the mandate has no line in collections_prev.csv."""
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

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 1
    assert collections[0]['sequence'] == 'FRST'
    assert collections[0]['mandate_id'] == 'MD0001'


def test_r82_rcur_when_in_collections_prev():
    """R-82: Sequence type is RCUR if the mandate has a line in collections_prev.csv."""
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

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 1
    assert collections[0]['sequence'] == 'RCUR'
    assert collections[0]['mandate_id'] == 'MD0001'


def test_r82_mixed_frst_and_rcur():
    """R-82: Multiple members with mixed sequence types - some FRST, some RCUR."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', 'CH333', '', 'regular', '2020-01-01', ''),
        _make_member('M0004', 'Diana', 'Test', '1975-01-01', '', '', '', '', 'CH444', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
        _make_mandate('MD0003', 'M0003', 'CH333', '2026-01-01', 'active'),
        _make_mandate('MD0004', 'M0004', 'CH444', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
        _make_owed('M0002', '80.00'),
        _make_owed('M0003', '60.00'),
        _make_owed('M0004', '40.00'),
    ]
    # Only MD0002 and MD0004 have been collected before
    collections_prev = [
        {'mandate_id': 'MD0002', 'date': '2026-01-15'},
        {'mandate_id': 'MD0004', 'date': '2026-01-15'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 4
    assert collections[0]['member_id'] == 'M0001'
    assert collections[0]['sequence'] == 'FRST'
    assert collections[1]['member_id'] == 'M0002'
    assert collections[1]['sequence'] == 'RCUR'
    assert collections[2]['member_id'] == 'M0003'
    assert collections[2]['sequence'] == 'FRST'
    assert collections[3]['member_id'] == 'M0004'
    assert collections[3]['sequence'] == 'RCUR'


def test_r82_mandate_not_in_owed():
    """R-82: Mandate in collections_prev but member not in owed is not collected."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = []
    collections_prev = [
        {'mandate_id': 'MD0001', 'date': '2026-01-15'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 0


def test_r82_multiple_mandates_same_member():
    """R-82: When a member has multiple mandates, only the selected one matters for sequence type."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2025-01-01', 'active'),
        _make_mandate('MD0002', 'M0001', 'CH222', '2026-06-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    collections_prev = [
        {'mandate_id': 'MD0002', 'date': '2026-01-15'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 1
    assert collections[0]['mandate_id'] == 'MD0002'
    assert collections[0]['sequence'] == 'RCUR'


def test_r82_mandate_in_prev_but_selected_not():
    """R-82: If the selected mandate is not in collections_prev, sequence is FRST."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2025-01-01', 'active'),
        _make_mandate('MD0002', 'M0001', 'CH222', '2026-06-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    collections_prev = [
        {'mandate_id': 'MD0001', 'date': '2026-01-15'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 1
    assert collections[0]['mandate_id'] == 'MD0002'
    assert collections[0]['sequence'] == 'FRST'


def test_r82_empty_collections_prev():
    """R-82: With empty collections_prev, all active mandates get FRST."""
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
    collections_prev = []

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 2
    assert collections[0]['sequence'] == 'FRST'
    assert collections[1]['sequence'] == 'FRST'


def test_r82_all_rcur():
    """R-82: When all mandates have been collected before, all get RCUR."""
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
    collections_prev = [
        {'mandate_id': 'MD0001', 'date': '2025-01-15'},
        {'mandate_id': 'MD0002', 'date': '2025-01-15'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 2
    assert collections[0]['sequence'] == 'RCUR'
    assert collections[1]['sequence'] == 'RCUR'


def test_r82_rcur_with_returned_member():
    """R-82: Returned members are excluded from collections."""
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
    collections_prev = [
        {'mandate_id': 'MD0001', 'date': '2026-01-15'},
        {'mandate_id': 'MD0002', 'date': '2026-01-15'},
    ]
    returned_members = {'M0002'}

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG, returned_members)

    assert len(collections) == 1
    assert collections[0]['member_id'] == 'M0001'
    assert collections[0]['sequence'] == 'RCUR'


def test_r82_extra_columns_in_prev():
    """R-82: collections_prev entries with extra columns should still be matched."""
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
        {'mandate_id': 'MD0001', 'date': '2026-01-15', 'extra_field': 'some_value'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 1
    assert collections[0]['sequence'] == 'RCUR'


def test_r82_case_sensitive_mandate_id():
    """R-82: mandate_id matching is case-sensitive."""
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
        {'mandate_id': 'md0001', 'date': '2026-01-15'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 1
    assert collections[0]['sequence'] == 'FRST'


def test_r82_non_active_mandate_in_prev():
    """R-82: A non-active mandate is not collected even if in collections_prev."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'revoked'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    collections_prev = [
        {'mandate_id': 'MD0001', 'date': '2026-01-15'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 0


if __name__ == '__main__':
    import traceback
    tests = [
        test_r82_frst_when_no_previous_collection,
        test_r82_rcur_when_in_collections_prev,
        test_r82_mixed_frst_and_rcur,
        test_r82_mandate_not_in_owed,
        test_r82_multiple_mandates_same_member,
        test_r82_mandate_in_prev_but_selected_not,
        test_r82_empty_collections_prev,
        test_r82_all_rcur,
        test_r82_rcur_with_returned_member,
        test_r82_extra_columns_in_prev,
        test_r82_case_sensitive_mandate_id,
        test_r82_non_active_mandate_in_prev,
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
