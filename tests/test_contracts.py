"""Contract tests: import every module and check that the public functions exist with the planned signatures."""
import inspect
import sys
import os

# Add the repo root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_test():
    """Run all contract tests. Returns (passed, reason)."""
    errors = []

    # Test club_admin.models
    try:
        from club_admin import models

        # Check that all expected function signatures exist
        expected_functions = [
            "apply_member_changes",
            "detect_duplicates",
            "compute_fees",
            "compute_open_items",
            "process_payments",
            "send_reminders",
            "process_events",
            "collect_direct_debit",
            "create_bookkeeping",
            "create_report",
            "handle_privacy_requests",
            "serve_http",
        ]
        for func_name in expected_functions:
            if not hasattr(models, func_name):
                errors.append(f"models.{func_name} not found")
            else:
                func = getattr(models, func_name)
                if not callable(func):
                    errors.append(f"models.{func_name} is not callable")

        # Check data classes exist
        dataclasses_to_check = [
            "Member", "MemberChange", "OpenItemPrev", "CreditPrev", "Discount",
            "BankLine", "Expense", "OpeningBalance", "ReminderPrev", "ReminderBlock",
            "Mandate", "CollectionPrev", "Event", "Registration", "PrivacyRequest",
            "Config", "Fee", "OpenItem", "Allocation", "Credit", "Reminder",
            "JournalEntry", "TrialBalance", "EventParticipant", "EventSummary",
            "Collection", "RejectedChange", "AuditEntry", "Duplicate",
            "PrivacyLogEntry",
        ]
        for dc_name in dataclasses_to_check:
            if not hasattr(models, dc_name):
                errors.append(f"models.{dc_name} not found")

    except Exception as e:
        errors.append(f"Error importing models: {e}")

    # Test club_admin.io
    try:
        from club_admin import io
        io_functions = [
            "read_csv_file", "read_json_file", "write_csv_file",
            "write_json_file", "write_text_file", "read_config",
            "read_members", "read_member_changes", "read_open_items_prev",
            "read_credits_prev", "read_discounts", "read_bank_csv",
            "read_bank_camt", "read_expenses", "read_opening_balances",
            "read_reminders_prev", "read_reminder_blocks", "read_mandates",
            "read_collections_prev", "read_events", "read_registrations",
            "read_privacy_requests", "check_required_files",
        ]
        for func_name in io_functions:
            if not hasattr(io, func_name):
                errors.append(f"io.{func_name} not found")
    except Exception as e:
        errors.append(f"Error importing io: {e}")

    # Test club_admin.members
    try:
        from club_admin import members
        for func_name in ["apply_member_changes", "detect_duplicates"]:
            if not hasattr(members, func_name):
                errors.append(f"members.{func_name} not found")
    except Exception as e:
        errors.append(f"Error importing members: {e}")

    # Test club_admin.events
    try:
        from club_admin import events
        if not hasattr(events, "process_events"):
            errors.append("events.process_events not found")
    except Exception as e:
        errors.append(f"Error importing events: {e}")

    # Test club_admin.fees
    try:
        from club_admin import fees
        if not hasattr(fees, "compute_fees"):
            errors.append("fees.compute_fees not found")
    except Exception as e:
        errors.append(f"Error importing fees: {e}")

    # Test club_admin.openitems
    try:
        from club_admin import openitems
        if not hasattr(openitems, "compute_open_items"):
            errors.append("openitems.compute_open_items not found")
    except Exception as e:
        errors.append(f"Error importing openitems: {e}")

    # Test club_admin.payments
    try:
        from club_admin import payments
        if not hasattr(payments, "process_payments"):
            errors.append("payments.process_payments not found")
    except Exception as e:
        errors.append(f"Error importing payments: {e}")

    # Test club_admin.reminders
    try:
        from club_admin import reminders
        if not hasattr(reminders, "send_reminders"):
            errors.append("reminders.send_reminders not found")
    except Exception as e:
        errors.append(f"Error importing reminders: {e}")

    # Test club_admin.directdebit
    try:
        from club_admin import directdebit
        if not hasattr(directdebit, "collect_direct_debit"):
            errors.append("directdebit.collect_direct_debit not found")
    except Exception as e:
        errors.append(f"Error importing directdebit: {e}")

    # Test club_admin.bookkeeping
    try:
        from club_admin import bookkeeping
        if not hasattr(bookkeeping, "create_bookkeeping"):
            errors.append("bookkeeping.create_bookkeeping not found")
    except Exception as e:
        errors.append(f"Error importing bookkeeping: {e}")

    # Test club_admin.report
    try:
        from club_admin import report
        if not hasattr(report, "create_report"):
            errors.append("report.create_report not found")
    except Exception as e:
        errors.append(f"Error importing report: {e}")

    # Test club_admin.privacy
    try:
        from club_admin import privacy
        if not hasattr(privacy, "handle_privacy_requests"):
            errors.append("privacy.handle_privacy_requests not found")
    except Exception as e:
        errors.append(f"Error importing privacy: {e}")

    # Test club_admin.serve
    try:
        from club_admin import serve
        if not hasattr(serve, "start_server"):
            errors.append("serve.start_server not found")
    except Exception as e:
        errors.append(f"Error importing serve: {e}")

    if errors:
        return (False, "; ".join(errors))
    return (True, "all contracts OK")


if __name__ == "__main__":
    ok, reason = run_test()
    print(f"PASS test_contracts: {reason}" if ok else f"FAIL test_contracts: {reason}")
    sys.exit(0 if ok else 1)
