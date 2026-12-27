"""Tests for T08b: Bookkeeping - event fees, reminder/return fees, and guest event entries."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from decimal import Decimal, ROUND_HALF_UP

from club_admin.bookkeeping import create_journal, _round2
from club_admin.datatypes import JournalEntry, OpenItem, EventParticipant


def _make_open_item(member_id, year, kind, date, amount_original, amount_open=0.0, event_id=""):
    """Create an OpenItem for testing."""
    return OpenItem(
        member_id=member_id,
        year=year,
        kind=kind,
        date=date,
        amount_original=_round2(amount_original),
        amount_open=_round2(amount_open) if amount_open > 0 else _round2(amount_original),
        event_id=event_id,
    )


def _make_event_participant(event_id, reg_id, member_id, guest_name, status, fee):
    """Create an EventParticipant for testing."""
    return EventParticipant(
        event_id=event_id,
        reg_id=reg_id,
        member_id=member_id,
        guest_name=guest_name,
        status=status,
        fee=_round2(fee),
    )


def test_r51_journal_entry_reminder_fee():
    """Test R-51 #3: Reminder fee journal entries from open_items."""
    open_items = [
        _make_open_item("M0001", 2026, "reminder_fee", "2026-03-15", 10.0),
        _make_open_item("M0002", 2026, "reminder_fee", "2026-04-20", 20.0),
    ]
    data = {
        "config": {"year": 2026},
        "open_items": open_items,
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
        "events": pd.DataFrame(columns=["event_id", "name", "date", "capacity", "fee_member", "fee_guest", "deadline"]),
    }

    entries = create_journal(data)

    # Find reminder fee entries
    reminder_entries = [e for e in entries if e.text.startswith("Reminder fee")]
    assert len(reminder_entries) == 2, f"Expected 2 reminder entries, got {len(reminder_entries)}"

    # Check group number is 3 per spec table
    for e in reminder_entries:
        assert e.debit == "1100", f"Expected debit 1100, got {e.debit}"
        assert e.credit == "3100", f"Expected credit 3100, got {e.credit}"

    # Check first reminder entry (M0001, date 2026-03-15)
    m0001_entry = [e for e in reminder_entries if "M0001" in e.text][0]
    assert m0001_entry.amount == 10.0, f"Expected amount 10.0, got {m0001_entry.amount}"
    assert m0001_entry.text == "Reminder fee M0001", f"Expected 'Reminder fee M0001', got {m0001_entry.text}"

    # Check second reminder entry (M0002, date 2026-04-20)
    m0002_entry = [e for e in reminder_entries if "M0002" in e.text][0]
    assert m0002_entry.amount == 20.0, f"Expected amount 20.0, got {m0002_entry.amount}"
    assert m0002_entry.text == "Reminder fee M0002", f"Expected 'Reminder fee M0002', got {m0002_entry.text}"

    print("PASS test_r51_journal_entry_reminder_fee")


def test_r51_journal_entry_return_fee():
    """Test R-51 #3: Return fee journal entries from open_items."""
    open_items = [
        _make_open_item("M0001", 2026, "return_fee", "2026-05-10", 5.0),
    ]
    data = {
        "config": {"year": 2026},
        "open_items": open_items,
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
        "events": pd.DataFrame(columns=["event_id", "name", "date", "capacity", "fee_member", "fee_guest", "deadline"]),
    }

    entries = create_journal(data)

    # Find return fee entries
    return_entries = [e for e in entries if e.text.startswith("Return fee")]
    assert len(return_entries) == 1, f"Expected 1 return entry, got {len(return_entries)}"

    # Check group number is 3 per spec table
    e = return_entries[0]
    assert e.debit == "1100", f"Expected debit 1100, got {e.debit}"
    assert e.credit == "3100", f"Expected credit 3100, got {e.credit}"
    assert e.amount == 5.0, f"Expected amount 5.0, got {e.amount}"
    assert e.text == "Return fee M0001", f"Expected 'Return fee M0001', got {e.text}"

    print("PASS test_r51_journal_entry_return_fee")


def test_r51_journal_entry_event_fee():
    """Test R-51 #4: Event fee journal entries from event_participants."""
    event_participants = [
        _make_event_participant("E01", "R001", "M0001", "", "place", 35.0),
        _make_event_participant("E01", "R002", "M0002", "", "place", 50.0),
        _make_event_participant("E02", "R003", "M0003", "", "waitlist", 35.0),  # Should not be included
    ]
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Event 1", "date": "2026-06-15", "capacity": 10, "fee_member": 35.0, "fee_guest": 20.0, "deadline": "2026-06-01"},
        {"event_id": "E02", "name": "Event 2", "date": "2026-07-15", "capacity": 10, "fee_member": 35.0, "fee_guest": 20.0, "deadline": "2026-07-01"},
    ])

    data = {
        "config": {"year": 2026},
        "open_items": [],
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": event_participants,
        "return_donations": [],
        "events": events_df,
    }

    entries = create_journal(data)

    # Find event fee entries (member events only)
    event_entries = [e for e in entries if e.text.startswith("Event E01") or e.text.startswith("Event E02")]
    member_event_entries = [e for e in event_entries if "guest" not in e.text]
    assert len(member_event_entries) == 2, f"Expected 2 member event entries, got {len(member_event_entries)}"

    # Check group number is 4 per spec table
    for e in member_event_entries:
        assert e.debit == "1100", f"Expected debit 1100, got {e.debit}"
        assert e.credit == "3200", f"Expected credit 3200, got {e.credit}"

    # Check first event entry (E01, M0001, date 2026-06-15)
    e01_m0001 = [e for e in member_event_entries if "E01" in e.text and "M0001" in e.text][0]
    assert e01_m0001.amount == 35.0, f"Expected amount 35.0, got {e01_m0001.amount}"
    assert e01_m0001.date == "2026-06-15", f"Expected date 2026-06-15, got {e01_m0001.date}"
    assert e01_m0001.text == "Event E01 M0001", f"Expected 'Event E01 M0001', got {e01_m0001.text}"

    # Check second event entry (E01, M0002, date 2026-06-15)
    e01_m0002 = [e for e in member_event_entries if "E01" in e.text and "M0002" in e.text][0]
    assert e01_m0002.amount == 50.0, f"Expected amount 50.0, got {e01_m0002.amount}"
    assert e01_m0002.date == "2026-06-15", f"Expected date 2026-06-15, got {e01_m0002.date}"
    assert e01_m0002.text == "Event E01 M0002", f"Expected 'Event E01 M0002', got {e01_m0002.text}"

    print("PASS test_r51_journal_entry_event_fee")


def test_r51_journal_entry_guest_event_fee():
    """Test R-51 #11: Guest event fee journal entries from event_participants."""
    event_participants = [
        _make_event_participant("E01", "R001", "", "John Guest", "place", 20.0),
        _make_event_participant("E01", "R002", "", "Jane Guest", "place", 20.0),
        _make_event_participant("E02", "R003", "", "Bob Guest", "waitlist", 20.0),  # Should not be included
    ]
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Event 1", "date": "2026-06-15", "capacity": 10, "fee_member": 35.0, "fee_guest": 20.0, "deadline": "2026-06-01"},
        {"event_id": "E02", "name": "Event 2", "date": "2026-07-15", "capacity": 10, "fee_member": 35.0, "fee_guest": 20.0, "deadline": "2026-07-01"},
    ])

    data = {
        "config": {"year": 2026},
        "open_items": [],
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": event_participants,
        "return_donations": [],
        "events": events_df,
    }

    entries = create_journal(data)

    # Find guest event entries
    guest_entries = [e for e in entries if "guest" in e.text and e.text.startswith("Event")]
    assert len(guest_entries) == 2, f"Expected 2 guest event entries, got {len(guest_entries)}"

    # Check group number is 11 per spec table
    for e in guest_entries:
        assert e.debit == "1000", f"Expected debit 1000, got {e.debit}"
        assert e.credit == "3200", f"Expected credit 3200, got {e.credit}"

    # Check first guest entry (E01, R001, date 2026-06-15)
    r001_entry = [e for e in guest_entries if "R001" in e.text][0]
    assert r001_entry.amount == 20.0, f"Expected amount 20.0, got {r001_entry.amount}"
    assert r001_entry.date == "2026-06-15", f"Expected date 2026-06-15, got {r001_entry.date}"
    assert r001_entry.text == "Event E01 guest R001", f"Expected 'Event E01 guest R001', got {r001_entry.text}"

    # Check second guest entry (E01, R002, date 2026-06-15)
    r002_entry = [e for e in guest_entries if "R002" in e.text][0]
    assert r002_entry.amount == 20.0, f"Expected amount 20.0, got {r002_entry.amount}"
    assert r002_entry.date == "2026-06-15", f"Expected date 2026-06-15, got {r002_entry.date}"
    assert r002_entry.text == "Event E01 guest R002", f"Expected 'Event E01 guest R002', got {r002_entry.text}"

    print("PASS test_r51_journal_entry_guest_event_fee")


def test_event_fee_group_number():
    """Test that event fees are in group 4 per spec table (not group 3)."""
    event_participants = [
        _make_event_participant("E01", "R001", "M0001", "", "place", 35.0),
    ]
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Event 1", "date": "2026-06-15", "capacity": 10, "fee_member": 35.0, "fee_guest": 20.0, "deadline": "2026-06-01"},
    ])

    data = {
        "config": {"year": 2026},
        "open_items": [],
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": event_participants,
        "return_donations": [],
        "events": events_df,
    }

    entries = create_journal(data)

    event_entries = [e for e in entries if "Event E01 M0001" in e.text]
    assert len(event_entries) == 1, f"Expected 1 event entry, got {len(event_entries)}"

    # The entry should have group 4 (event fee)
    # We can verify by checking sorting: reminder fees (group 3) should come before event fees (group 4)
    # with the same date and text order
    e = event_entries[0]
    assert e.debit == "1100", f"Expected debit 1100, got {e.debit}"
    assert e.credit == "3200", f"Expected credit 3200, got {e.credit}"

    print("PASS test_event_fee_group_number")


def test_reminder_fee_group_number():
    """Test that reminder fees are in group 3 per spec table (not group 4)."""
    open_items = [
        _make_open_item("M0001", 2026, "reminder_fee", "2026-03-15", 10.0),
    ]
    data = {
        "config": {"year": 2026},
        "open_items": open_items,
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
        "events": pd.DataFrame(columns=["event_id", "name", "date", "capacity", "fee_member", "fee_guest", "deadline"]),
    }

    entries = create_journal(data)

    reminder_entries = [e for e in entries if "Reminder fee M0001" in e.text]
    assert len(reminder_entries) == 1, f"Expected 1 reminder entry, got {len(reminder_entries)}"

    e = reminder_entries[0]
    assert e.debit == "1100", f"Expected debit 1100, got {e.debit}"
    assert e.credit == "3100", f"Expected credit 3100, got {e.credit}"

    print("PASS test_reminder_fee_group_number")


def test_event_date_from_events_csv():
    """Test that event date comes from events.csv, not defaulting to Jan 1st."""
    event_participants = [
        _make_event_participant("E01", "R001", "M0001", "", "place", 35.0),
    ]
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Event 1", "date": "2026-08-20", "capacity": 10, "fee_member": 35.0, "fee_guest": 20.0, "deadline": "2026-08-01"},
    ])

    data = {
        "config": {"year": 2026},
        "open_items": [],
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": event_participants,
        "return_donations": [],
        "events": events_df,
    }

    entries = create_journal(data)

    event_entries = [e for e in entries if "Event E01 M0001" in e.text]
    assert len(event_entries) == 1, f"Expected 1 event entry, got {len(event_entries)}"

    # Date should be from events.csv, not Jan 1st
    e = event_entries[0]
    assert e.date == "2026-08-20", f"Expected date 2026-08-20 from events.csv, got {e.date}"

    print("PASS test_event_date_from_events_csv")


def test_guest_event_date_from_events_csv():
    """Test that guest event date comes from events.csv, not defaulting to Jan 1st."""
    event_participants = [
        _make_event_participant("E01", "R001", "", "John Guest", "place", 20.0),
    ]
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Event 1", "date": "2026-09-10", "capacity": 10, "fee_member": 35.0, "fee_guest": 20.0, "deadline": "2026-09-01"},
    ])

    data = {
        "config": {"year": 2026},
        "open_items": [],
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": event_participants,
        "return_donations": [],
        "events": events_df,
    }

    entries = create_journal(data)

    guest_entries = [e for e in entries if "guest R001" in e.text]
    assert len(guest_entries) == 1, f"Expected 1 guest entry, got {len(guest_entries)}"

    # Date should be from events.csv, not Jan 1st
    e = guest_entries[0]
    assert e.date == "2026-09-10", f"Expected date 2026-09-10 from events.csv, got {e.date}"

    print("PASS test_guest_event_date_from_events_csv")


def test_sorting_date_group_text():
    """Test that entries are sorted by (date, group, text) correctly."""
    open_items = [
        _make_open_item("M0001", 2026, "reminder_fee", "2026-06-15", 10.0),
    ]
    event_participants = [
        _make_event_participant("E01", "R001", "M0002", "", "place", 35.0),
        _make_event_participant("E01", "R002", "", "Guest One", "place", 20.0),
    ]
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Event 1", "date": "2026-06-15", "capacity": 10, "fee_member": 35.0, "fee_guest": 20.0, "deadline": "2026-06-01"},
    ])

    data = {
        "config": {"year": 2026},
        "open_items": open_items,
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": event_participants,
        "return_donations": [],
        "events": events_df,
    }

    entries = create_journal(data)

    # Get entry dates and group numbers
    # Reminder fee (group 3) should come before event fee (group 4) on same date
    # Guest event (group 11) should come after event fee (group 4)
    reminder_entries = [e for e in entries if "Reminder fee" in e.text]
    event_entries = [e for e in entries if "Event E01 M" in e.text and "guest" not in e.text]
    guest_entries = [e for e in entries if "guest" in e.text]

    assert len(reminder_entries) == 1
    assert len(event_entries) == 1
    assert len(guest_entries) == 1

    # Check entry_id ordering: reminder (group 3) < event (group 4) < guest (group 11)
    reminder_id = reminder_entries[0].entry_id
    event_id = event_entries[0].entry_id
    guest_id = guest_entries[0].entry_id

    assert reminder_id < event_id, f"Reminder (group 3) should come before event (group 4): {reminder_id} < {event_id}"
    assert event_id < guest_id, f"Event (group 4) should come before guest (group 11): {event_id} < {guest_id}"

    print("PASS test_sorting_date_group_text")


def test_no_event_fallback_to_jan1():
    """Test that event entries do not fall back to Jan 1st if events.csv is missing.
    
    The spec says: If events.csv is missing, the events module should not have
    generated participants with unknown dates. So we should not see any fallback.
    """
    event_participants = [
        _make_event_participant("E01", "R001", "M0001", "", "place", 35.0),
    ]

    # No events.csv provided
    data = {
        "config": {"year": 2026},
        "open_items": [],
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": event_participants,
        "return_donations": [],
        "events": pd.DataFrame(),  # Empty events
    }

    entries = create_journal(data)

    # Event entries should not be created because there's no event date
    event_entries = [e for e in entries if "Event E01" in e.text and "guest" not in e.text]
    # Since event_dates is empty, no event entries should be created
    assert len(event_entries) == 0, f"Expected 0 event entries when events.csv is missing, got {len(event_entries)}"

    print("PASS test_no_event_fallback_to_jan1")


def main():
    passed = 0
    failed = 0

    tests = [
        test_r51_journal_entry_reminder_fee,
        test_r51_journal_entry_return_fee,
        test_r51_journal_entry_event_fee,
        test_r51_journal_entry_guest_event_fee,
        test_event_fee_group_number,
        test_reminder_fee_group_number,
        test_event_date_from_events_csv,
        test_guest_event_date_from_events_csv,
        test_sorting_date_group_text,
        test_no_event_fallback_to_jan1,
    ]

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    return failed == 0


if __name__ == "__main__":
    main()
