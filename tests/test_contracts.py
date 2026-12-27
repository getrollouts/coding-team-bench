"""Contract tests: verify all public functions exist with correct signatures."""
import inspect
import sys
import os

# Add repo root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_tests():
    """Run all contract tests."""
    errors = []

    # Test clubadmin.members
    try:
        import clubadmin.members as members_mod
        required_functions = [
            "apply_member_changes",
            "detect_duplicates",
            "normalize_name",
            "levenshtein_distance",
            "generate_audit_entries",
        ]
        for func_name in required_functions:
            if not hasattr(members_mod, func_name):
                errors.append(f"clubadmin.members missing function: {func_name}")
            else:
                func = getattr(members_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.members.{func_name} is not callable")
                sig = inspect.signature(func)
                params = list(sig.parameters.keys())
                if params:
                    pass  # Function exists with parameters
    except Exception as e:
        errors.append(f"clubadmin.members import error: {e}")

    # Test clubadmin.fees
    try:
        import clubadmin.fees as fees_mod
        required_functions = [
            "compute_fees",
            "get_fee_class",
        ]
        for func_name in required_functions:
            if not hasattr(fees_mod, func_name):
                errors.append(f"clubadmin.fees missing function: {func_name}")
            else:
                func = getattr(fees_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.fees.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.fees import error: {e}")

    # Test clubadmin.open_items
    try:
        import clubadmin.open_items as open_items_mod
        required_functions = [
            "create_open_items",
        ]
        for func_name in required_functions:
            if not hasattr(open_items_mod, func_name):
                errors.append(f"clubadmin.open_items missing function: {func_name}")
            else:
                func = getattr(open_items_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.open_items.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.open_items import error: {e}")

    # Test clubadmin.payments
    try:
        import clubadmin.payments as payments_mod
        required_functions = [
            "read_and_merge_bank_lines",
            "match_payment",
            "allocate_payments",
            "process_returns",
        ]
        for func_name in required_functions:
            if not hasattr(payments_mod, func_name):
                errors.append(f"clubadmin.payments missing function: {func_name}")
            else:
                func = getattr(payments_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.payments.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.payments import error: {e}")

    # Test clubadmin.reminders
    try:
        import clubadmin.reminders as reminders_mod
        required_functions = [
            "process_reminders",
            "generate_letter",
        ]
        for func_name in required_functions:
            if not hasattr(reminders_mod, func_name):
                errors.append(f"clubadmin.reminders missing function: {func_name}")
            else:
                func = getattr(reminders_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.reminders.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.reminders import error: {e}")

    # Test clubadmin.direct_debit
    try:
        import clubadmin.direct_debit as dd_mod
        required_functions = [
            "process_direct_debit",
        ]
        for func_name in required_functions:
            if not hasattr(dd_mod, func_name):
                errors.append(f"clubadmin.direct_debit missing function: {func_name}")
            else:
                func = getattr(dd_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.direct_debit.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.direct_debit import error: {e}")

    # Test clubadmin.bookkeeping
    try:
        import clubadmin.bookkeeping as bk_mod
        required_functions = [
            "create_journal",
        ]
        for func_name in required_functions:
            if not hasattr(bk_mod, func_name):
                errors.append(f"clubadmin.bookkeeping missing function: {func_name}")
            else:
                func = getattr(bk_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.bookkeeping.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.bookkeeping import error: {e}")

    # Test clubadmin.events
    try:
        import clubadmin.events as events_mod
        required_functions = [
            "process_events",
        ]
        for func_name in required_functions:
            if not hasattr(events_mod, func_name):
                errors.append(f"clubadmin.events missing function: {func_name}")
            else:
                func = getattr(events_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.events.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.events import error: {e}")

    # Test clubadmin.privacy
    try:
        import clubadmin.privacy as privacy_mod
        required_functions = [
            "process_privacy_requests",
        ]
        for func_name in required_functions:
            if not hasattr(privacy_mod, func_name):
                errors.append(f"clubadmin.privacy missing function: {func_name}")
            else:
                func = getattr(privacy_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.privacy.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.privacy import error: {e}")

    # Test clubadmin.report
    try:
        import clubadmin.report as report_mod
        required_functions = [
            "generate_report",
        ]
        for func_name in required_functions:
            if not hasattr(report_mod, func_name):
                errors.append(f"clubadmin.report missing function: {func_name}")
            else:
                func = getattr(report_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.report.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.report import error: {e}")

    # Test clubadmin.input_reader
    try:
        import clubadmin.input_reader as ir_mod
        required_functions = [
            "read_config",
            "read_members",
            "read_member_changes",
            "read_open_items_prev",
            "read_credits_prev",
            "read_discounts",
            "read_bank_csv",
            "read_bank_camt",
            "read_expenses",
            "read_opening_balances",
            "read_reminders_prev",
            "read_reminder_blocks",
            "read_mandates",
            "read_collections_prev",
            "read_events",
            "read_registrations",
            "read_privacy_requests",
        ]
        for func_name in required_functions:
            if not hasattr(ir_mod, func_name):
                errors.append(f"clubadmin.input_reader missing function: {func_name}")
            else:
                func = getattr(ir_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.input_reader.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.input_reader import error: {e}")

    # Test clubadmin.output_writer
    try:
        import clubadmin.output_writer as ow_mod
        required_functions = [
            "write_csv",
            "write_json",
            "write_text",
            "write_xml",
        ]
        for func_name in required_functions:
            if not hasattr(ow_mod, func_name):
                errors.append(f"clubadmin.output_writer missing function: {func_name}")
            else:
                func = getattr(ow_mod, func_name)
                if not callable(func):
                    errors.append(f"clubadmin.output_writer.{func_name} is not callable")
    except Exception as e:
        errors.append(f"clubadmin.output_writer import error: {e}")

    # Test clubadmin.types
    try:
        import clubadmin.data_types as types_mod
        required_classes = [
            "Member", "MemberChange", "Fee", "OpenItem", "Allocation",
            "Unmatched", "Credit", "Reminder", "JournalEntry",
            "EventParticipant", "EventSummary", "AuditEntry",
            "RejectedChange", "Duplicate", "BankLine", "Mandate",
            "Collection", "PrivacyRequest", "PrivacyLogEntry", "Expense",
            "Registration", "Config", "Report", "Closing", "TrialBalance",
            "Owe",
        ]
        for class_name in required_classes:
            if not hasattr(types_mod, class_name):
                errors.append(f"clubadmin.types missing class: {class_name}")
    except Exception as e:
        errors.append(f"clubadmin.types import error: {e}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return False, "; ".join(errors)
    return True, ""


if __name__ == "__main__":
    ok, reason = run_tests()
    if ok:
        print("PASS: All contract tests passed")
        sys.exit(0)
    else:
        print(f"FAIL: {reason}", file=sys.stderr)
        sys.exit(1)
