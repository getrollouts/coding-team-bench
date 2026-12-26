"""Tests for T11bc: Direct debit - produce collections.csv (F-51)."""

import os
import sys
import csv
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.direct_debit import process_direct_debit
from clubadmin.output import write_csv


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


def test_f51_collections_csv_format():
    """F-51: collections.csv must have columns mandate_id, member_id, sequence, amount."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert len(collections) == 1
    collection = collections[0]
    assert set(collection.keys()) == {'mandate_id', 'member_id', 'sequence', 'amount'}
    assert collection['mandate_id'] == 'MD0001'
    assert collection['member_id'] == 'M0001'
    assert collection['sequence'] == 'FRST'
    assert collection['amount'] == '120.00'


def test_f51_sorted_by_member_id():
    """F-51: collections.csv must be sorted by member_id."""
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

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert len(collections) == 4
    member_ids = [c['member_id'] for c in collections]
    assert member_ids == ['M0001', 'M0002', 'M0003', 'M0005']


def test_f51_amount_two_decimals():
    """F-51: Amounts must be formatted with exactly two decimals."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '123.45'),
    ]

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert collections[0]['amount'] == '123.45'


def test_f51_amount_integer():
    """F-51: Amounts with no decimal part must still have two decimals (e.g., 120.00)."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', 120),
    ]

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert collections[0]['amount'] == '120.00'


def test_f51_empty_when_nothing_to_collect():
    """F-51: No collections.csv if nothing to collect (write empty file)."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = []

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert len(collections) == 0


def test_f51_empty_when_no_active_mandate():
    """F-51: No collections if no active mandate."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'revoked'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert len(collections) == 0


def test_f51_write_csv_produces_correct_format():
    """F-51: write_csv produces correct CSV format with header and data."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    with tempfile.TemporaryDirectory() as tmp_dir:
        write_csv(tmp_dir, 'collections.csv', collections,
                  ['mandate_id', 'member_id', 'sequence', 'amount'])

        with open(os.path.join(tmp_dir, 'collections.csv'), 'r') as f:
            content = f.read()

        lines = content.strip().split('\n')
        assert lines[0] == 'mandate_id,member_id,sequence,amount'
        assert len(lines) == 2
        assert lines[1] == 'MD0001,M0001,FRST,120.00'


def test_f51_write_empty_csv():
    """F-51: write_csv with empty list produces header-only file."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        write_csv(tmp_dir, 'collections.csv', [],
                  ['mandate_id', 'member_id', 'sequence', 'amount'])

        with open(os.path.join(tmp_dir, 'collections.csv'), 'r') as f:
            content = f.read()

        lines = content.strip().split('\n')
        assert lines[0] == 'mandate_id,member_id,sequence,amount'
        assert len(lines) == 1


def test_f51_collections_returned_from_process_direct_debit():
    """The collections list is properly returned from process_direct_debit()."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]

    result = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert isinstance(result, tuple)
    assert len(result) == 2
    collections, pain008 = result
    assert isinstance(collections, list)


def test_f51_rcur_sequence_in_csv():
    """F-51: RCUR sequence is correctly included in collections.csv."""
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


def test_f51_frst_sequence_in_csv():
    """F-51: FRST sequence is correctly included in collections.csv."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert len(collections) == 1
    assert collections[0]['sequence'] == 'FRST'


def test_f51_mixed_frst_rcur():
    """F-51: Mixed FRST and RCUR sequences are correctly handled."""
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
        {'mandate_id': 'MD0002', 'date': '2026-01-15'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    assert len(collections) == 2
    assert collections[0]['member_id'] == 'M0001'
    assert collections[0]['sequence'] == 'FRST'
    assert collections[1]['member_id'] == 'M0002'
    assert collections[1]['sequence'] == 'RCUR'


def test_f51_amount_from_owed():
    """F-51: Amount in collections.csv comes from owed.csv."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '99.99'),
    ]

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert collections[0]['amount'] == '99.99'


def test_f51_mandate_id_from_active_mandate():
    """F-51: mandate_id comes from the selected active mandate."""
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

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG)

    assert len(collections) == 1
    assert collections[0]['mandate_id'] == 'MD0002'


def test_f51_no_collection_if_returned():
    """F-51: Returned members are not included in collections."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0001', '120.00'),
    ]
    returned_members = {'M0001'}

    collections, _ = process_direct_debit(members, mandates, owed, [], CONFIG, returned_members)

    assert len(collections) == 0


def test_f51_integration_with_write_csv():
    """Integration: write_csv with collections produces valid CSV that can be read back."""
    members = [
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
    ]
    owed = [
        _make_owed('M0002', '80.00'),
        _make_owed('M0001', '120.00'),
    ]
    collections_prev = [
        {'mandate_id': 'MD0001', 'date': '2026-01-15'},
    ]

    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    with tempfile.TemporaryDirectory() as tmp_dir:
        write_csv(tmp_dir, 'collections.csv', collections,
                  ['mandate_id', 'member_id', 'sequence', 'amount'])

        with open(os.path.join(tmp_dir, 'collections.csv'), 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 2
        assert rows[0]['member_id'] == 'M0001'
        assert rows[0]['sequence'] == 'RCUR'
        assert rows[0]['amount'] == '120.00'
        assert rows[1]['member_id'] == 'M0002'
        assert rows[1]['sequence'] == 'FRST'
        assert rows[1]['amount'] == '80.00'


if __name__ == '__main__':
    import traceback
    tests = [
        test_f51_collections_csv_format,
        test_f51_sorted_by_member_id,
        test_f51_amount_two_decimals,
        test_f51_amount_integer,
        test_f51_empty_when_nothing_to_collect,
        test_f51_empty_when_no_active_mandate,
        test_f51_write_csv_produces_correct_format,
        test_f51_write_empty_csv,
        test_f51_collections_returned_from_process_direct_debit,
        test_f51_rcur_sequence_in_csv,
        test_f51_frst_sequence_in_csv,
        test_f51_mixed_frst_rcur,
        test_f51_amount_from_owed,
        test_f51_mandate_id_from_active_mandate,
        test_f51_no_collection_if_returned,
        test_f51_integration_with_write_csv,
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
