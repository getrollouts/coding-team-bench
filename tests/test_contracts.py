#!/usr/bin/env python3
"""Contract tests: imports every module and checks that the public functions exist with the planned signatures."""
import inspect
import sys
import os

# Add the repo root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run():
    """Run all contract tests."""
    tests_passed = []
    tests_failed = []

    # Define expected public functions per module
    expected_functions = {
        "clubadmin.members": [
            ("apply_member_changes", ["members", "changes", "today"]),
            ("detect_duplicates", ["members"]),
            ("normalize_name", ["name"]),
            ("levenshtein_distance", ["s1", "s2"]),
            ("anonymize_deleted_member", ["member"]),
        ],
        "clubadmin.fees": [
            ("compute_fees", ["members", "config_year", "annual_fees", "family_cap", "discounts"]),
            ("determine_fee_class", ["member", "status_history", "birth_date", "date"]),
            ("is_member_on_date", ["member", "date"]),
        ],
        "clubadmin.payments": [
            ("use_credits_before_bank", ["credits_prev", "open_items", "year"]),
            ("process_bank_lines", ["bank_files", "camt_files", "members", "open_items", "config", "allocations"]),
            ("process_returns", ["bank_lines", "allocations", "open_items", "config", "matched_payments"]),
            ("use_credits_after_bank", ["credits_prev", "open_items", "today"]),
            ("produce_payment_outputs", ["allocations", "open_items", "credits"]),
        ],
        "clubadmin.reminders": [
            ("process_reminders", ["open_items", "members", "config", "reminders_prev", "reminder_blocks", "mandates", "collections_prev"]),
            ("determine_overdue_days", ["due_date", "join_date", "today"]),
            ("determine_reminder_level", ["overdue_days", "previous_max_level"]),
            ("generate_reminder_letter", ["member", "config", "level", "year", "open_items_lines", "open_amount", "fee"]),
        ],
        "clubadmin.bookkeeping": [
            ("compute_journal", ["open_items", "allocations", "expenses", "opening_balances", "config"]),
        ],
        "clubadmin.events": [
            ("process_events", ["events", "registrations", "config"]),
        ],
        "clubadmin.reports": [
            ("generate_report", ["members", "fees", "open_items", "journal", "config"]),
        ],
        "clubadmin.privacy": [
            ("process_privacy_requests", ["requests", "members", "audit_entries", "fees", "allocations", "open_items", "reminders", "participants"]),
        ],
        "clubadmin.input": [
            ("read_config", ["input_dir"]),
            ("read_members", ["input_dir"]),
            ("read_member_changes", ["input_dir"]),
            ("read_open_items_prev", ["input_dir"]),
            ("read_credits_prev", ["input_dir"]),
            ("read_bank_files", ["input_dir"]),
            ("read_camt_files", ["input_dir"]),
            ("read_reminders_prev", ["input_dir"]),
            ("read_reminder_blocks", ["input_dir"]),
            ("read_mandates", ["input_dir"]),
            ("read_collections_prev", ["input_dir"]),
            ("read_events", ["input_dir"]),
            ("read_registrations", ["input_dir"]),
            ("read_privacy_requests", ["input_dir"]),
            ("read_expenses", ["input_dir"]),
            ("read_opening_balances", ["input_dir"]),
            ("read_discounts", ["input_dir"]),
        ],
        "clubadmin.data_types": [
            ("round_half_up", ["value"]),
            ("fmt_amount", ["value"]),
            ("write_csv_file", ["filepath", "rows", "header"]),
            ("write_json_file", ["filepath", "data"]),
        ],
    }

    for module_name, functions in expected_functions.items():
        try:
            module = __import__(module_name, fromlist=["*"])
            for func_name, expected_params in functions:
                if not hasattr(module, func_name):
                    tests_failed.append(f"{module_name}.{func_name}: function not found")
                    continue
                func = getattr(module, func_name)
                if not callable(func):
                    tests_failed.append(f"{module_name}.{func_name}: not callable")
                    continue
                sig = inspect.signature(func)
                params = list(sig.parameters.keys())
                if set(params) != set(expected_params):
                    tests_failed.append(
                        f"{module_name}.{func_name}: expected params {expected_params}, got {params}"
                    )
                else:
                    tests_passed.append(f"{module_name}.{func_name}: OK")
        except Exception as e:
            tests_failed.append(f"{module_name}: import error - {e}")

    for t in tests_passed:
        print(f"PASS {t}")
    for t in tests_failed:
        print(f"FAIL {t}")

    if tests_failed:
        print(f"RESULT passed={len(tests_passed)} failed={len(tests_failed)}")
        raise AssertionError(f"{len(tests_failed)} contract test(s) failed")
    else:
        print(f"RESULT passed={len(tests_passed)} failed={len(tests_failed)}")


if __name__ == "__main__":
    run()
