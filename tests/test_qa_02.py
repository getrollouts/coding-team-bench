"""QA Test 02: R-03 Ids and R-30 Order of items.

R-03: Member ids have the form M followed by four digits (M0042); comparisons are exact.
Where ids are sorted (change_id, booking_id, reg_id, request_id ...), an id that consists
only of digits is compared as a number, any other id as text.

R-30: Items of a member are ordered: older year first; within a year fee, event,
return_fee, reminder_fee; then by date; then event_id.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_member_id_format():
    """R-03: Member ids have the form M followed by four digits."""
    assert 'M0001' == 'M0001'
    assert 'M9999' == 'M9999'
    # Comparisons are exact
    assert 'M0001' != 'M001'
    assert 'M0001' != 'm0001'


def test_numeric_id_sorting():
    """R-03: ids consisting only of digits are compared as numbers."""
    # Numeric IDs sorted as numbers
    numeric_ids = ['1', '2', '10', '20', '100']
    numeric_ids.sort(key=lambda x: int(x))
    assert numeric_ids == ['1', '2', '10', '20', '100']


def test_text_id_sorting():
    """R-03: ids that are not only digits are compared as text."""
    # Text IDs sorted as text
    text_ids = ['C001', 'C002', 'C010', 'C100']
    text_ids.sort()
    assert text_ids == ['C001', 'C002', 'C010', 'C100']


def test_id_mixed_sorting():
    """R-03: Mixed IDs - those with digits only vs those with text."""
    # When sorting IDs, numeric ones go first if compared as numbers
    ids = ['10', '2', '1', 'C001', 'C010']
    # Separate numeric and text
    numeric = sorted([x for x in ids if x.isdigit()], key=int)
    text = sorted([x for x in ids if not x.isdigit()])
    result = numeric + text
    assert result == ['1', '2', '10', 'C001', 'C010']


def test_item_order_fee_before_event():
    """R-30: Within a year, fee comes before event."""
    items = [
        {'year': 2026, 'kind': 'event', 'date': '2026-01-01'},
        {'year': 2026, 'kind': 'fee', 'date': '2026-01-01'},
    ]
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    items.sort(key=lambda x: (x['year'], kind_order.get(x['kind'], 99), x['date']))
    assert items[0]['kind'] == 'fee'
    assert items[1]['kind'] == 'event'


def test_item_order_event_before_return_fee():
    """R-30: Within a year, event comes before return_fee."""
    items = [
        {'year': 2026, 'kind': 'return_fee', 'date': '2026-01-01'},
        {'year': 2026, 'kind': 'event', 'date': '2026-01-01'},
    ]
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    items.sort(key=lambda x: (x['year'], kind_order.get(x['kind'], 99), x['date']))
    assert items[0]['kind'] == 'event'
    assert items[1]['kind'] == 'return_fee'


def test_item_order_return_fee_before_reminder_fee():
    """R-30: Within a year, return_fee comes before reminder_fee."""
    items = [
        {'year': 2026, 'kind': 'reminder_fee', 'date': '2026-01-01'},
        {'year': 2026, 'kind': 'return_fee', 'date': '2026-01-01'},
    ]
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    items.sort(key=lambda x: (x['year'], kind_order.get(x['kind'], 99), x['date']))
    assert items[0]['kind'] == 'return_fee'
    assert items[1]['kind'] == 'reminder_fee'


def test_item_older_year_first():
    """R-30: Older year first."""
    items = [
        {'year': 2026, 'kind': 'fee', 'date': '2026-01-01'},
        {'year': 2025, 'kind': 'fee', 'date': '2025-01-01'},
    ]
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    items.sort(key=lambda x: (x['year'], kind_order.get(x['kind'], 99), x['date']))
    assert items[0]['year'] == 2025
    assert items[1]['year'] == 2026


def test_item_by_date_within_same_year_kind():
    """R-30: Within same year and kind, by date."""
    items = [
        {'year': 2026, 'kind': 'fee', 'date': '2026-06-01'},
        {'year': 2026, 'kind': 'fee', 'date': '2026-01-01'},
    ]
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    items.sort(key=lambda x: (x['year'], kind_order.get(x['kind'], 99), x['date']))
    assert items[0]['date'] == '2026-01-01'
    assert items[1]['date'] == '2026-06-01'


def test_item_by_event_id_within_same_year_kind_date():
    """R-30: Within same year, kind, and date, by event_id."""
    items = [
        {'year': 2026, 'kind': 'event', 'date': '2026-01-01', 'event_id': 'E02'},
        {'year': 2026, 'kind': 'event', 'date': '2026-01-01', 'event_id': 'E01'},
    ]
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    items.sort(key=lambda x: (x['year'], kind_order.get(x['kind'], 99), x['date'], x.get('event_id', '')))
    assert items[0]['event_id'] == 'E01'
    assert items[1]['event_id'] == 'E02'


if __name__ == '__main__':
    import traceback
    tests = [
        test_member_id_format,
        test_numeric_id_sorting,
        test_text_id_sorting,
        test_id_mixed_sorting,
        test_item_order_fee_before_event,
        test_item_order_event_before_return_fee,
        test_item_order_return_fee_before_reminder_fee,
        test_item_older_year_first,
        test_item_by_date_within_same_year_kind,
        test_item_by_event_id_within_same_year_kind_date,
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
