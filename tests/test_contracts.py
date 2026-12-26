"""Contract tests: check that all public functions exist with the planned signatures.

This test imports every module and verifies that the expected functions exist.
"""

import sys
import os
import inspect

# Add the repository root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def check_function(module, func_name, expected_params):
    """Check that a function exists with the expected parameters.

    Args:
        module: The module to check.
        func_name: The function name.
        expected_params: List of expected parameter names.

    Returns:
        True if the function exists with the right signature, False otherwise.
    """
    if not hasattr(module, func_name):
        print(f"  {module.__name__}.{func_name}: MISSING")
        return False
    func = getattr(module, func_name)
    if not callable(func):
        print(f"  {module.__name__}.{func_name}: NOT CALLABLE")
        return False
    try:
        sig = inspect.signature(func)
        params = list(sig.parameters.keys())
        # Check that all expected params are present
        for param in expected_params:
            if param not in params:
                print(f"  {module.__name__}.{func_name}: MISSING PARAM '{param}' (has {params})")
                return False
        return True
    except Exception as e:
        print(f"  {module.__name__}.{func_name}: ERROR checking signature: {e}")
        return False


def main():
    modules = [
        ("clubadmin.members", [
            ("apply_member_changes", ["members", "changes", "today"]),
            ("detect_duplicates", ["members"]),
            ("normalize_name", ["text"]),
            ("levenshtein_distance", ["s1", "s2"]),
            ("get_fee_class", ["status", "birth_date", "date"]),
        ]),
        ("clubadmin.fees", [
            ("compute_fees", ["members", "config", "discounts"]),
            ("get_fee_class_for_date", ["status", "birth_date", "date", "all_members", "member_changes"]),
        ]),
        ("clubadmin.open_items", [
            ("create_open_items", ["members", "fees", "open_items_prev", "config"]),
            ("compute_owed", ["open_items"]),
        ]),
        ("clubadmin.payments", [
            ("read_bank_lines", ["input_dir"]),
            ("match_payment", ["bank_line", "members", "open_items"]),
            ("allocate_payments", ["bank_lines", "open_items", "credits_prev", "config"]),
            ("compute_allocations", ["allocations"]),
            ("compute_credits", ["credits"]),
        ]),
        ("clubadmin.reminders", [
            ("process_reminders", ["members", "open_items", "owed", "config", "reminders_prev", "reminder_blocks", "mandates"]),
            ("generate_reminder_letter", ["member", "reminder", "open_items", "config"]),
        ]),
        ("clubadmin.direct_debit", [
            ("process_direct_debit", ["members", "mandates", "owed", "collections_prev", "config"]),
            ("generate_pain008", ["mandates", "config"]),
        ]),
        ("clubadmin.bookkeeping", [
            ("create_journal_entries", ["members", "open_items", "allocations", "credits", "expenses", "opening_balances", "config", "event_fees", "reminder_items", "return_items"]),
        ]),
        ("clubadmin.events", [
            ("process_events", ["members", "events", "registrations", "config"]),
        ]),
        ("clubadmin.reports", [
            ("generate_report", ["members", "fees", "allocations", "open_items", "journal", "config"]),
        ]),
        ("clubadmin.privacy", [
            ("process_privacy_requests", ["members", "privacy_requests", "audit", "fees", "allocations", "open_items", "reminders", "participants", "config"]),
        ]),
        ("clubadmin.http_server", [
            ("run_http_server", ["input_dir", "port"]),
        ]),
        ("clubadmin.input", [
            ("read_config", ["input_dir"]),
            ("read_csv_file", ["input_dir", "filename"]),
            ("read_members", ["input_dir"]),
            ("read_member_changes", ["input_dir"]),
            ("read_open_items_prev", ["input_dir"]),
            ("read_credits_prev", ["input_dir"]),
            ("read_discounts", ["input_dir"]),
            ("read_bank_csv_files", ["input_dir"]),
            ("read_camt_files", ["input_dir"]),
            ("read_expenses", ["input_dir"]),
            ("read_opening_balances", ["input_dir"]),
            ("read_reminders_prev", ["input_dir"]),
            ("read_reminder_blocks", ["input_dir"]),
            ("read_mandates", ["input_dir"]),
            ("read_collections_prev", ["input_dir"]),
            ("read_events", ["input_dir"]),
            ("read_registrations", ["input_dir"]),
            ("read_privacy_requests", ["input_dir"]),
        ]),
        ("clubadmin.output", [
            ("write_csv", ["output_dir", "filename", "rows", "fieldnames"]),
            ("write_json", ["output_dir", "filename", "data"]),
            ("write_text_file", ["output_dir", "filename", "content"]),
            ("write_directory", ["output_dir", "subdir", "files"]),
            ("format_amount", ["value"]),
            ("format_date", ["value"]),
        ]),
        ("clubadmin.rounding", [
            ("round_half_up", ["value", "decimals"]),
            ("format_amount", ["value"]),
        ]),
    ]

    failed = 0
    passed = 0

    for module_name, functions in modules:
        try:
            module = __import__(module_name, fromlist=[""])
        except Exception as e:
            print(f"FAIL {module_name}: Cannot import - {e}")
            failed += 1
            continue

        module_ok = True
        for func_name, expected_params in functions:
            if not check_function(module, func_name, expected_params):
                module_ok = False
                failed += 1

        if module_ok:
            print(f"PASS {module_name}")
            passed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
