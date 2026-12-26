#!/usr/bin/env python3
"""Tests for C23: Journal entry for donations (account 3300).

Tests that journal entries are created for donations per R-51 #8:
- debit 1020 (Bank), credit 3300 (Donations)
- payment date, text "Donation <booking_id>"
"""

import os
import sys
import tempfile
import csv
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from club_admin.datatypes import JournalEntry
from club_admin.bookkeeping import create_journal, write_journal, write_trial_balance, write_closing


def _make_donation(booking_id, date, amount, sender="Spende"):
    return {
        'booking_id': booking_id,
        'date': date,
        'amount': amount,
        'sender': sender,
    }


def test_donation_journal_entry():
    """R-51 #8: Donation creates journal entry: debit 1020, credit 3300."""
    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame({'account': ['1020'], 'balance': [1000.0]}),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [
            _make_donation('B001', '2026-03-15', 50.00, 'Donation'),
        ],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }
    entries = create_journal(data)
    
    # Find the donation entry
    donation_entries = [e for e in entries if e.text.startswith('Donation')]
    assert len(donation_entries) == 1, f"Expected 1 donation entry, got {len(donation_entries)}"
    
    entry = donation_entries[0]
    assert entry.debit == '1020', f"Expected debit 1020, got {entry.debit}"
    assert entry.credit == '3300', f"Expected credit 3300, got {entry.credit}"
    assert entry.amount == 50.00, f"Expected amount 50.00, got {entry.amount}"
    assert entry.text == 'Donation B001', f"Expected text 'Donation B001', got {entry.text}"
    assert entry.date == '2026-03-15', f"Expected date 2026-03-15, got {entry.date}"


def test_donation_with_spende_in_sender():
    """R-51 #8: Donation with 'Spende' in sender is detected."""
    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame(),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [
            _make_donation('B002', '2026-04-01', 100.00, 'Spende'),
        ],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }
    entries = create_journal(data)
    
    donation_entries = [e for e in entries if e.text.startswith('Donation')]
    assert len(donation_entries) == 1
    entry = donation_entries[0]
    assert entry.debit == '1020'
    assert entry.credit == '3300'
    assert entry.amount == 100.00


def test_donation_with_donation_in_reference():
    """R-51 #8: Donation with 'donation' in reference is detected."""
    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame(),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [
            _make_donation('B003', '2026-05-01', 25.00, 'Anonymous'),
        ],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }
    entries = create_journal(data)
    
    donation_entries = [e for e in entries if e.text.startswith('Donation')]
    assert len(donation_entries) == 1
    entry = donation_entries[0]
    assert entry.debit == '1020'
    assert entry.credit == '3300'
    assert entry.amount == 25.00


def test_donation_in_trial_balance():
    """Account 3300 must appear in trial_balance.csv."""
    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame(),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [
            _make_donation('B004', '2026-06-01', 75.00, 'Donation'),
        ],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }
    create_journal(data)
    write_trial_balance(data)
    
    output_dir = data['output_dirs']['output_dir']
    trial_balance_path = os.path.join(output_dir, 'trial_balance.csv')
    
    with open(trial_balance_path, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    accounts = [row['account'] for row in rows]
    assert '3300' in accounts, f"Expected account 3300 in trial_balance.csv, got {accounts}"
    
    # Check that 3300 has correct values
    for row in rows:
        if row['account'] == '3300':
            assert row['debit'] == '0.00', f"Expected debit 0.00 for account 3300, got {row['debit']}"
            assert row['credit'] == '75.00', f"Expected credit 75.00 for account 3300, got {row['credit']}"


def test_donation_in_closing():
    """Account 3300 must be included in closing.json income calculation."""
    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame(),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [
            _make_donation('B005', '2026-07-01', 200.00, 'Donation'),
        ],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }
    create_journal(data)
    write_closing(data)
    
    output_dir = data['output_dirs']['output_dir']
    closing_path = os.path.join(output_dir, 'closing.json')
    
    with open(closing_path, 'r') as f:
        closing_data = json.load(f)
    
    # Income should include donations (3300 is in 3000-3999 range)
    assert closing_data['income'] == 200.00, f"Expected income 200.00, got {closing_data['income']}"


def test_empty_donations():
    """Empty donations list should not create any donation entries."""
    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame(),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }
    entries = create_journal(data)
    
    donation_entries = [e for e in entries if e.text.startswith('Donation')]
    assert len(donation_entries) == 0, f"Expected 0 donation entries, got {len(donation_entries)}"


def test_multiple_donations():
    """Multiple donations should each create a journal entry."""
    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame(),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [
            _make_donation('B006', '2026-01-15', 10.00, 'Donation'),
            _make_donation('B007', '2026-02-20', 20.00, 'Spende'),
            _make_donation('B008', '2026-03-25', 30.00, 'Donation'),
        ],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }
    entries = create_journal(data)
    
    donation_entries = [e for e in entries if e.text.startswith('Donation')]
    assert len(donation_entries) == 3, f"Expected 3 donation entries, got {len(donation_entries)}"
    
    # Check amounts
    amounts = sorted([e.amount for e in donation_entries])
    assert amounts == [10.00, 20.00, 30.00], f"Expected amounts [10, 20, 30], got {amounts}"


def test_donation_booking_id_format():
    """Donation text should include booking_id in format 'Donation <booking_id>'."""
    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame(),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [
            _make_donation('B1234', '2026-01-01', 5.00, 'Donation'),
        ],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }
    entries = create_journal(data)
    
    donation_entries = [e for e in entries if e.text.startswith('Donation')]
    assert len(donation_entries) == 1
    assert donation_entries[0].text == 'Donation B1234'


if __name__ == "__main__":
    import traceback
    
    tests = [
        test_donation_journal_entry,
        test_donation_with_spende_in_sender,
        test_donation_with_donation_in_reference,
        test_donation_in_trial_balance,
        test_donation_in_closing,
        test_empty_donations,
        test_multiple_donations,
        test_donation_booking_id_format,
    ]
    
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
