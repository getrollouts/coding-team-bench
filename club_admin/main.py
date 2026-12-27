#!/usr/bin/env python3
"""Main entry point for the club administration system.

Orchestrates the processing pipeline in the order specified by
CLIENT_SPEC.md section 2.2, calling each module independently.
Each step is wrapped in try/except so that a failing step only
leaves its own outputs out while other outputs are still written.
"""

import sys
import os
import json
import pandas as pd
import warnings
import traceback
import importlib
import inspect

from club_admin.config import load_config
from club_admin.io import (
    read_csv_file, discover_files,
    write_csv_file, write_json_file,
    write_text_file, write_xml_file,
    write_text_file_with_dir,
)
from club_admin.datatypes import (
    Member, MemberChange, RejectedChange, AuditEntry, DuplicatePair,
    FeeRecord, OpenItem, BankLine, Allocation, UnmatchedPayment,
    CreditRecord, JournalEntry, TrialBalanceRow, ClosingReport,
    ReminderRecord, Mandate, CollectionRecord, Event, Registration,
    EventParticipant, EventSummary, PrivacyRequest, PrivacyLogEntry,
    Expense, OpeningBalance, AnnualReport,
)


def _setup_output_dirs(output_dir: str) -> dict[str, str]:
    """Create all needed output subdirectories."""
    os.makedirs(output_dir, exist_ok=True)
    for subdir in ['letters', 'privacy']:
        os.makedirs(os.path.join(output_dir, subdir), exist_ok=True)
    return {
        'output_dir': output_dir,
        'letters_dir': os.path.join(output_dir, 'letters'),
        'privacy_dir': os.path.join(output_dir, 'privacy'),
    }


def _write_empty_csv(output_dir: str, filename: str, columns: list[str]) -> None:
    """Write an empty CSV with just headers."""
    df = pd.DataFrame(columns=columns)
    write_csv_file(output_dir, filename, df)


# ===================================================================
# STEP 1: Load configuration and input data
# ===================================================================

def load_all_inputs(input_dir: str, config: dict) -> dict:
    """Read all input files from the input directory."""
    data = {
        'config': config,
        'input_dir': input_dir,
        'output_dirs': None,
        'members': read_csv_file(os.path.join(input_dir, 'members.csv')),
        'member_changes': read_csv_file(os.path.join(input_dir, 'member_changes.csv')),
        'discounts': read_csv_file(os.path.join(input_dir, 'discounts.csv')),
        'open_items_prev': read_csv_file(os.path.join(input_dir, 'open_items_prev.csv')),
        'credits_prev': read_csv_file(os.path.join(input_dir, 'credits_prev.csv')),
        'bank_csv_files': discover_files(input_dir, 'bank_*.csv'),
        'camt_xml_files': discover_files(input_dir, 'camt_*.xml'),
        'expenses': read_csv_file(os.path.join(input_dir, 'expenses.csv')),
        'opening_balances': read_csv_file(os.path.join(input_dir, 'opening_balances.csv')),
        'reminders_prev': read_csv_file(os.path.join(input_dir, 'reminders_prev.csv')),
        'reminder_blocks': read_csv_file(os.path.join(input_dir, 'reminder_blocks.csv')),
        'mandates': read_csv_file(os.path.join(input_dir, 'mandates.csv')),
        'collections_prev': read_csv_file(os.path.join(input_dir, 'collections_prev.csv')),
        'events': read_csv_file(os.path.join(input_dir, 'events.csv')),
        'registrations': read_csv_file(os.path.join(input_dir, 'registrations.csv')),
        'privacy_requests': read_csv_file(os.path.join(input_dir, 'privacy_requests.csv')),
    }
    return data


# ===================================================================
# Pipeline step wrappers
# ===================================================================

def _run_step(step_name: str, func, data: dict, *args, **kwargs):
    """Run a pipeline step with try/except isolation."""
    try:
        result = func(data, *args, **kwargs)
        return result
    except NotImplementedError:
        print("[WARNING] %s not yet implemented (NotImplementedError)" % step_name, file=sys.stderr)
        return None
    except Exception as e:
        print("[WARNING] %s failed: %s" % (step_name, e), file=sys.stderr)
        print("  %s" % traceback.format_exc(), file=sys.stderr)
        return None


# ===================================================================
# Module function discovery
# ===================================================================

MODULE_FUNCTIONS = {
    'members': [
        'apply_changes', 'find_duplicates', 'write_members_current',
        'write_rejected_changes', 'write_audit', 'write_duplicates',
    ],
    'fees': ['compute_fees', 'write_fees'],
    'open_items': ['create_open_items', 'write_open_items'],
    'bank': ['parse_bank_lines'],
    'matching': ['match_payments'],
    'payments': [
        'allocate_payments', 'use_credits', 'process_returns',
        'write_allocations', 'write_unmatched', 'write_credits',
        'write_donations', 'write_owed',
    ],
    'bookkeeping': [
        'create_journal', 'write_journal',
        'write_trial_balance', 'write_closing',
    ],
    'reminders': [
        'compute_reminders', 'write_reminders', 'write_letters',
    ],
    'direct_debit': [
        'process_direct_debit', 'write_collections', 'write_pain008',
    ],
    'events': [
        'process_events', 'write_event_participants', 'write_events_summary',
    ],
    'report': ['generate_report', 'write_report'],
    'privacy': [
        'handle_privacy_requests', 'write_privacy_log',
    ],
}


def _try_import_module(module_name: str):
    """Try to import a club_admin module, returning None if not found."""
    try:
        return importlib.import_module('club_admin.%s' % module_name)
    except ImportError:
        return None


# ===================================================================
# Main pipeline
# ===================================================================

def main(input_dir: str, output_dir: str) -> None:
    """Run the full processing pipeline."""
    config = load_config(input_dir)
    data = load_all_inputs(input_dir, config)
    data['output_dirs'] = _setup_output_dirs(output_dir)
    year = config.get('year', 2026)

    # Step 1: Apply member changes (T02)
    members_mod = _try_import_module('members')
    if members_mod:
        data['members_current'] = _run_step('members.apply_changes', members_mod.apply_changes, data)
        data['rejected_changes'] = _run_step('members.find_duplicates', members_mod.find_duplicates, data)
        _run_step('members.write_members_current', members_mod.write_members_current, data)
        _run_step('members.write_rejected_changes', members_mod.write_rejected_changes, data)
        _run_step('members.write_audit', members_mod.write_audit, data)
        _run_step('members.write_duplicates', members_mod.write_duplicates, data)
    else:
        print("[WARNING] club_admin.members not found", file=sys.stderr)
        _write_empty_csv(output_dir, 'members_current.csv',
                        ['member_id', 'first_name', 'last_name', 'birth_date', 'street',
                         'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'])
        _write_empty_csv(output_dir, 'duplicates.csv', ['member_id_a', 'member_id_b', 'reason'])
        _write_empty_csv(output_dir, 'rejected_changes.csv', ['change_id', 'member_id', 'field', 'reason'])
        _write_empty_csv(output_dir, 'audit.csv', ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])

    # Step 2: Compute fees (T03)
    fees_mod = _try_import_module('fees')
    if fees_mod:
        data['fees'] = _run_step('fees.compute_fees', fees_mod.compute_fees, data)
        _run_step('fees.write_fees', fees_mod.write_fees, data)
    else:
        print("[WARNING] club_admin.fees not found", file=sys.stderr)
        _write_empty_csv(output_dir, 'fees.csv',
                        ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                         'discount', 'family_reduction', 'fee'])

    # Step 3: Create open items (T04)
    oi_mod = _try_import_module('open_items')
    if oi_mod:
        data['open_items'] = _run_step('open_items.create_open_items', oi_mod.create_open_items, data)
    else:
        data['open_items'] = []
        print("[WARNING] club_admin.open_items not found", file=sys.stderr)

    # Step 4: Parse bank lines (T05)
    bank_mod = _try_import_module('bank')
    if bank_mod:
        data['bank_lines'] = _run_step('bank.parse_bank_lines', bank_mod.parse_bank_lines, data)
    else:
        print("[WARNING] club_admin.bank not found", file=sys.stderr)
        data['bank_lines'] = []

    # Step 5: Process events (T11)
    evt_mod = _try_import_module('events')
    if evt_mod:
        _run_step('events.process_events', evt_mod.process_events, data)
        if evt_mod.create_event_open_items and data.get('open_items'):
            event_oi = evt_mod.create_event_open_items(data)
            if event_oi:
                data['open_items'].extend(event_oi)

    # Step 6: Use credits before bank lines (R-47)
    pay_mod = _try_import_module('payments')
    if pay_mod:
        _run_step('payments.use_credits_before', pay_mod.use_credits_before, data)

    # Step 7: Match payments (T06)
    match_mod = _try_import_module('matching')
    if match_mod:
        data['matched'] = _run_step('matching.match_payments', match_mod.match_payments, data)
    else:
        print("[WARNING] club_admin.matching not found", file=sys.stderr)
        data['matched'] = None

    # Step 8: Allocate payments (R-46)
    if pay_mod:
        _run_step('payments.allocate_payments', pay_mod.allocate_payments, data)
        _run_step('payments.use_credits_after', pay_mod.use_credits_after, data)
        _run_step('payments.process_returns', pay_mod.process_returns, data)
        _run_step('payments.write_allocations', pay_mod.write_allocations, data)
        _run_step('payments.write_unmatched', pay_mod.write_unmatched, data)
        _run_step('payments.write_credits', pay_mod.write_credits, data)
        _run_step('payments.write_donations', pay_mod.write_donations, data)

    # Step 9: Reminders (T09)
    rem_mod = _try_import_module('reminders')
    if rem_mod:
        _run_step('reminders.compute_reminders', rem_mod.compute_reminders, data)
        _run_step('reminders.write_reminders', rem_mod.write_reminders, data)
        _run_step('reminders.write_letters', rem_mod.write_letters, data)
    else:
        print("[WARNING] club_admin.reminders not found", file=sys.stderr)
        _write_empty_csv(output_dir, 'reminders.csv',
                        ['member_id', 'year', 'level', 'open_amount', 'fee'])

    # Step 10: Bookkeeping (T08)
    book_mod = _try_import_module('bookkeeping')
    if book_mod:
        _run_step('bookkeeping.create_journal', book_mod.create_journal, data)
        _run_step('bookkeeping.write_journal', book_mod.write_journal, data)
        _run_step('bookkeeping.write_trial_balance', book_mod.write_trial_balance, data)
        _run_step('bookkeeping.write_closing', book_mod.write_closing, data)
    else:
        print("[WARNING] club_admin.bookkeeping not found", file=sys.stderr)
        _write_empty_csv(output_dir, 'journal.csv',
                        ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])
        _write_empty_csv(output_dir, 'trial_balance.csv',
                        ['account', 'debit', 'credit', 'balance'])
        write_json_file(output_dir, 'closing.json',
                        {'year': year, 'income': 0.0, 'expenses': 0.0, 'result': 0.0, 'balances': {}})

    # Step 11: Direct debit (T10)
    dd_mod = _try_import_module('direct_debit')
    if dd_mod:
        _run_step('direct_debit.process_direct_debit', dd_mod.process_direct_debit, data)
        _run_step('direct_debit.write_collections', dd_mod.write_collections, data)
        _run_step('direct_debit.write_pain008', dd_mod.write_pain008, data)
    else:
        print("[WARNING] club_admin.direct_debit not found", file=sys.stderr)
        _write_empty_csv(output_dir, 'collections.csv', ['mandate_id', 'member_id', 'sequence', 'amount'])

    # Step 12: Events summary
    if evt_mod:
        _run_step('events.write_event_participants', evt_mod.write_event_participants, data)
        _run_step('events.write_events_summary', evt_mod.write_events_summary, data)

    # Step 13: Privacy (R-90, R-91) - after all other processing
    priv_mod = _try_import_module('privacy')
    if priv_mod:
        _run_step('privacy.handle_privacy_requests', priv_mod.handle_privacy_requests, data)
        _run_step('privacy.write_privacy_log', priv_mod.write_privacy_log, data)
        # Re-write members_current and audit with anonymized/deleted members
        if members_mod:
            _run_step('members.write_members_current', members_mod.write_members_current, data)
            _run_step('members.write_audit', members_mod.write_audit, data)
    else:
        print("[WARNING] club_admin.privacy not found", file=sys.stderr)
        _write_empty_csv(output_dir, 'privacy_log.csv', ['request_id', 'date', 'member_id', 'type', 'result'])

    # Step 14: Report (F-70) - after privacy handling so deleted members are excluded
    rep_mod = _try_import_module('report')
    if rep_mod:
        _run_step('report.generate_report', rep_mod.generate_report, data)
        _run_step('report.write_report', rep_mod.write_report, data)
    else:
        print("[WARNING] club_admin.report not found", file=sys.stderr)
        write_json_file(output_dir, 'report.json', {})

    # Step 15: Write owed.csv and open_items.csv from payments module
    if pay_mod:
        _run_step('payments.write_owed', pay_mod.write_owed, data)
        _run_step('payments.write_open_items', pay_mod.write_open_items, data)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
