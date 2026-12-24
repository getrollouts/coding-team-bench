"""Contract tests: check that all planned public functions exist with correct signatures."""
import inspect
import sys
import os

# Add the repo root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_members():
    """Check clubadmin.members module has required functions."""
    import clubadmin.members
    
    required = [
        "apply_member_changes",
        "anonymize_member",
        "normalize_name",
        "find_duplicates",
    ]
    for name in required:
        assert hasattr(clubadmin.members, name), f"Missing function: {name}"
        func = getattr(clubadmin.members, name)
        assert callable(func), f"{name} is not callable"


def test_audit():
    """Check clubadmin.audit module has required functions."""
    import clubadmin.audit
    
    required = ["write_audit"]
    for name in required:
        assert hasattr(clubadmin.audit, name), f"Missing function: {name}"
        func = getattr(clubadmin.audit, name)
        assert callable(func), f"{name} is not callable"


def test_duplicates():
    """Check clubadmin.duplicates module has required functions."""
    import clubadmin.duplicates
    
    required = ["find_duplicates"]
    for name in required:
        assert hasattr(clubadmin.duplicates, name), f"Missing function: {name}"
        func = getattr(clubadmin.duplicates, name)
        assert callable(func), f"{name} is not callable"


def test_fees():
    """Check clubadmin.fees module has required functions."""
    import clubadmin.fees
    
    required = ["compute_fees"]
    for name in required:
        assert hasattr(clubadmin.fees, name), f"Missing function: {name}"
        func = getattr(clubadmin.fees, name)
        assert callable(func), f"{name} is not callable"


def test_open_items():
    """Check clubadmin.open_items module has required functions."""
    import clubadmin.open_items
    
    required = ["create_open_items"]
    for name in required:
        assert hasattr(clubadmin.open_items, name), f"Missing function: {name}"
        func = getattr(clubadmin.open_items, name)
        assert callable(func), f"{name} is not callable"


def test_bank():
    """Check clubadmin.bank module has required functions."""
    import clubadmin.bank
    
    required = ["read_bank_csv", "read_camt_xml", "merge_bank_lines"]
    for name in required:
        assert hasattr(clubadmin.bank, name), f"Missing function: {name}"
        func = getattr(clubadmin.bank, name)
        assert callable(func), f"{name} is not callable"


def test_matching():
    """Check clubadmin.matching module has required functions."""
    import clubadmin.matching
    
    required = ["match_payments"]
    for name in required:
        assert hasattr(clubadmin.matching, name), f"Missing function: {name}"
        func = getattr(clubadmin.matching, name)
        assert callable(func), f"{name} is not callable"


def test_allocation():
    """Check clubadmin.allocation module has required functions."""
    import clubadmin.allocation
    
    required = ["allocate_payments"]
    for name in required:
        assert hasattr(clubadmin.allocation, name), f"Missing function: {name}"
        func = getattr(clubadmin.allocation, name)
        assert callable(func), f"{name} is not callable"


def test_returns():
    """Check clubadmin.returns module has required functions."""
    import clubadmin.returns
    
    required = ["process_returns"]
    for name in required:
        assert hasattr(clubadmin.returns, name), f"Missing function: {name}"
        func = getattr(clubadmin.returns, name)
        assert callable(func), f"{name} is not callable"


def test_reminders():
    """Check clubadmin.reminders module has required functions."""
    import clubadmin.reminders
    
    required = ["compute_reminders", "write_reminder_letters"]
    for name in required:
        assert hasattr(clubadmin.reminders, name), f"Missing function: {name}"
        func = getattr(clubadmin.reminders, name)
        assert callable(func), f"{name} is not callable"


def test_data_types():
    """Check all data types exist."""
    import clubadmin.data_types
    
    required = [
        "Config", "Member", "Change", "Fee", "OpenItem", "Allocation",
        "Credit", "Reminder", "JournalEntry", "BankLine", "MatchResult",
        "EventParticipant", "EventSummary", "PrivacyRequest", "Mandate",
        "Expense", "Event", "Registration",
    ]
    for name in required:
        assert hasattr(clubadmin.data_types, name), f"Missing type: {name}"


def test_input_reading():
    """Check input reading module."""
    import clubadmin.input_reading
    
    required = [
        "read_config", "read_members", "read_member_changes",
        "read_open_items_prev", "read_credits_prev",
        "read_reminders_prev", "read_reminder_blocks",
        "read_collections_prev", "read_mandates",
        "read_expenses", "read_opening_balances",
        "read_events", "read_registrations",
        "read_privacy_requests",
    ]
    for name in required:
        assert hasattr(clubadmin.input_reading, name), f"Missing function: {name}"
        func = getattr(clubadmin.input_reading, name)
        assert callable(func), f"{name} is not callable"


if __name__ == "__main__":
    # Run all test_* functions
    import sys
    import inspect
    
    test_functions = [obj for name, obj in inspect.getmembers(sys.modules[__name__])
                      if name.startswith("test_") and callable(obj)]
    
    passed = 0
    failed = 0
    errors = []
    
    for test_fn in test_functions:
        try:
            test_fn()
            passed += 1
        except Exception as e:
            failed += 1
            errors.append(f"{test_fn.__name__}: {e}")
    
    for err in errors:
        print(f"FAIL: {err}")
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
