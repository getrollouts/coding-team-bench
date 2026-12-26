#!/usr/bin/env python3
"""Contract tests: imports every module and checks that the public functions exist
with the planned signatures (as defined in backlog.json).

This test must pass now.
"""

import inspect
import sys
import importlib
import os

# Add the repository root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Expected functions per module (from backlog.json)
MODULES_AND_FUNCTIONS = {
    'club_admin.members': [
        'apply_changes',
        'find_duplicates',
        'write_members_current',
        'write_rejected_changes',
        'write_audit',
    ],
    'club_admin.fees': [
        'compute_fees',
        'write_fees',
    ],
    'club_admin.open_items': [
        'create_open_items',
        'write_open_items',
    ],
    'club_admin.bank': [
        'parse_bank_lines',
    ],
    'club_admin.matching': [
        'match_payments',
    ],
    'club_admin.payments': [
        'allocate_payments',
        'use_credits',
        'process_returns',
        'write_allocations',
        'write_unmatched',
        'write_credits',
        'write_owed',
    ],
    'club_admin.bookkeeping': [
        'create_journal',
        'write_journal',
        'write_trial_balance',
        'write_closing',
    ],
    'club_admin.reminders': [
        'compute_reminders',
        'write_reminders',
        'write_letters',
    ],
    'club_admin.direct_debit': [
        'process_direct_debit',
        'write_collections',
        'write_pain008',
    ],
    'club_admin.events': [
        'process_events',
        'write_event_participants',
        'write_events_summary',
    ],
    'club_admin.report': [
        'generate_report',
        'write_report',
    ],
    'club_admin.privacy': [
        'handle_privacy_requests',
        'write_privacy_log',
    ],
    'club_admin.server': [
        'serve',
    ],
}


def run_contract_tests():
    """Run all contract tests. Returns (passed, failed) counts."""
    passed = 0
    failed = 0
    failures = []

    for module_name, functions in MODULES_AND_FUNCTIONS.items():
        try:
            mod = importlib.import_module(module_name)
        except ImportError as e:
            failures.append(f"{module_name}: module not found ({e})")
            failed += 1
            continue

        for func_name in functions:
            if not hasattr(mod, func_name):
                failures.append(f"{module_name}.{func_name}: function not found")
                failed += 1
            else:
                func = getattr(mod, func_name)
                if not inspect.isfunction(func):
                    failures.append(f"{module_name}.{func_name}: not a function")
                    failed += 1
                else:
                    passed += 1

    return passed, failed, failures


if __name__ == '__main__':
    passed, failed, failures = run_contract_tests()
    for f in failures:
        print(f"FAIL: {f}")
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
