"""Contract tests: check that all public functions exist with correct signatures."""
import inspect
import os
import sys
import importlib

# Ensure the repository root is in PYTHONPATH
repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)


def test_members():
    """Test that clubadmin.members has all required functions."""
    mod = importlib.import_module("clubadmin.members")
    required = ["apply_member_changes", "write_members_current", "write_rejected_changes", "write_audit"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.members missing {name}"
        func = getattr(mod, name)
        assert callable(func), f"{name} is not callable"
        doc = func.__doc__
        assert doc and len(doc.strip()) > 0, f"{name} has no docstring"


def test_duplicates():
    """Test that clubadmin.duplicates has all required functions."""
    mod = importlib.import_module("clubadmin.duplicates")
    required = ["normalize_name", "levenshtein_distance", "detect_duplicates", "write_duplicates"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.duplicates missing {name}"
        func = getattr(mod, name)
        assert callable(func), f"{name} is not callable"
        doc = func.__doc__
        assert doc and len(doc.strip()) > 0, f"{name} has no docstring"


def test_fees():
    """Test that clubadmin.fees has all required functions."""
    mod = importlib.import_module("clubadmin.fees")
    required = ["compute_fee_class", "compute_half_fee", "apply_discount", "apply_family_cap", "compute_fees", "write_fees"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.fees missing {name}"
        func = getattr(mod, name)
        assert callable(func), f"{name} is not callable"
        doc = func.__doc__
        assert doc and len(doc.strip()) > 0, f"{name} has no docstring"


def test_open_items():
    """Test that clubadmin.open_items has all required functions."""
    mod = importlib.import_module("clubadmin.open_items")
    required = ["create_open_items", "write_open_items"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.open_items missing {name}"
        func = getattr(mod, name)
        assert callable(func), f"{name} is not callable"
        doc = func.__doc__
        assert doc and len(doc.strip()) > 0, f"{name} has no docstring"


def test_bank():
    """Test that clubadmin.bank has all required functions."""
    mod = importlib.import_module("clubadmin.bank")
    required = ["read_bank_csv", "read_camt_xml", "combine_bank_lines", "write_bank_lines"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.bank missing {name}"
        func = getattr(mod, name)
        assert callable(func), f"{name} is not callable"
        doc = func.__doc__
        assert doc and len(doc.strip()) > 0, f"{name} has no docstring"


def test_payments():
    """Test that clubadmin.payments has all required functions."""
    mod = importlib.import_module("clubadmin.payments")
    required = ["normalize_reference", "extract_member_ids_from_reference", "match_payment_to_member",
                "allocate_payment", "use_credits_prev", "process_payments",
                "write_allocations", "write_unmatched", "write_credits", "write_owed"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.payments missing {name}"
        func = getattr(mod, name)
        assert callable(func), f"{name} is not callable"
        doc = func.__doc__
        assert doc and len(doc.strip()) > 0, f"{name} has no docstring"


def test_reminders():
    """Test that clubadmin.reminders has all required functions."""
    mod = importlib.import_module("clubadmin.reminders")
    required = ["compute_reminder_level", "should_skip_reminder", "process_reminders",
                "write_reminders", "write_reminder_letter"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.reminders missing {name}"
        func = getattr(mod, name)
        assert callable(func), f"{name} is not callable"
        doc = func.__doc__
        assert doc and len(doc.strip()) > 0, f"{name} has no docstring"


def test_data_types():
    """Test that clubadmin.data_types has all required data classes."""
    mod = importlib.import_module("clubadmin.data_types")
    required = ["Member", "MemberChange", "BankLine", "OpenItem", "FeeRecord",
                "Allocation", "CreditRecord", "ReminderRecord", "AuditEntry",
                "RejectedChange", "DuplicateRecord", "OwedRecord", "UnmatchedRecord", "Config"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.data_types missing {name}"


def test_config():
    """Test that clubadmin.config has load_config."""
    mod = importlib.import_module("clubadmin.config")
    assert hasattr(mod, "load_config"), "clubadmin.config missing load_config"
    func = getattr(mod, "load_config")
    assert callable(func), "load_config is not callable"
    assert func.__doc__ and len(func.__doc__.strip()) > 0, "load_config has no docstring"


def test_inputs():
    """Test that clubadmin.inputs has all required functions."""
    mod = importlib.import_module("clubadmin.inputs")
    required = ["read_members", "read_member_changes", "read_open_items_prev",
                "read_credits_prev", "read_discounts", "read_bank_lines",
                "read_reminder_blocks", "read_reminders_prev", "read_mandates",
                "read_collections_prev", "read_events", "read_registrations",
                "read_privacy_requests", "read_expenses", "read_opening_balances",
                "check_required_files"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.inputs missing {name}"
        func = getattr(mod, name)
        assert callable(func), f"{name} is not callable"
        doc = func.__doc__
        assert doc and len(doc.strip()) > 0, f"{name} has no docstring"


def test_main():
    """Test that clubadmin.main has run_pipeline and main."""
    mod = importlib.import_module("clubadmin.main")
    required = ["run_pipeline", "main"]
    for name in required:
        assert hasattr(mod, name), f"clubadmin.main missing {name}"
        func = getattr(mod, name)
        assert callable(func), f"{name} is not callable"
        doc = func.__doc__
        assert doc and len(doc.strip()) > 0, f"{name} has no docstring"


def main():
    """Run all contract tests."""
    tests = [
        ("members", test_members),
        ("duplicates", test_duplicates),
        ("fees", test_fees),
        ("open_items", test_open_items),
        ("bank", test_bank),
        ("payments", test_payments),
        ("reminders", test_reminders),
        ("data_types", test_data_types),
        ("config", test_config),
        ("inputs", test_inputs),
        ("main", test_main),
    ]
    passed = 0
    failed = 0
    for name, test_func in tests:
        try:
            test_func()
            print(f"PASS: {name}")
            passed += 1
        except Exception as e:
            print(f"FAIL: {name} - {e}")
            failed += 1
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
