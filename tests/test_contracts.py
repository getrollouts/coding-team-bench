"""Contract tests: check that all public functions exist with planned signatures."""
import sys
import inspect
import importlib


def test_module_imports():
    """Test that all modules can be imported."""
    modules = ['club_admin.data_types', 'club_admin.config', 'club_admin.io',
               'club_admin.members', 'club_admin.fees', 'club_admin.main']
    for mod_name in modules:
        try:
            mod = importlib.import_module(mod_name)
            print(f"PASS: {mod_name} imported successfully")
        except Exception as e:
            print(f"FAIL: {mod_name} import failed: {e}")
            return False
    return True


def test_types_dataclasses():
    """Test that all expected dataclasses exist in types module."""
    from club_admin import data_types
    expected = ['Member', 'Change', 'FeeRecord', 'Duplicate', 'RejectedChange',
                'AuditEntry', 'Config', 'Discount', 'OpenItem', 'Allocation',
                'UnmatchedPayment', 'Credit', 'Reminder', 'Collection',
                'EventParticipant', 'EventSummary', 'JournalEntry',
                'TrialBalance', 'PrivacyLog', 'Report']
    for name in expected:
        if not hasattr(data_types, name):
            print(f"FAIL: data_types.{name} not found")
            return False
    print(f"PASS: All {len(expected)} types found in club_admin.data_types")
    return True


def test_config_functions():
    """Test that config module has expected functions."""
    from club_admin import config
    expected = ['load_config', 'normalize_name']
    for name in expected:
        if not hasattr(config, name):
            print(f"FAIL: config.{name} not found")
            return False
        func = getattr(config, name)
        if not callable(func):
            print(f"FAIL: config.{name} is not callable")
            return False
    print(f"PASS: All {len(expected)} functions found in club_admin.config")
    return True


def test_io_functions():
    """Test that io module has expected functions."""
    from club_admin import io
    expected = ['read_csv_optional', 'read_csv_required', 'read_members',
                'read_changes', 'read_discounts', 'write_csv', 'write_json',
                'write_text']
    for name in expected:
        if not hasattr(io, name):
            print(f"FAIL: io.{name} not found")
            return False
        func = getattr(io, name)
        if not callable(func):
            print(f"FAIL: io.{name} is not callable")
            return False
    print(f"PASS: All {len(expected)} functions found in club_admin.io")
    return True


def test_members_functions():
    """Test that members module has expected functions."""
    from club_admin import members
    expected = ['apply_changes', 'detect_duplicates', 'anonymise_deleted',
                'process_members', 'levenshtein_distance']
    for name in expected:
        if not hasattr(members, name):
            print(f"FAIL: members.{name} not found")
            return False
        func = getattr(members, name)
        if not callable(func):
            print(f"FAIL: members.{name} is not callable")
            return False
    print(f"PASS: All {len(expected)} functions found in club_admin.members")
    return True


def test_fees_functions():
    """Test that fees module has expected functions."""
    from club_admin import fees
    expected = ['round_half_up', 'determine_fee_class_at_date', 'member_owes_half',
                'compute_fees']
    for name in expected:
        if not hasattr(fees, name):
            print(f"FAIL: fees.{name} not found")
            return False
        func = getattr(fees, name)
        if not callable(func):
            print(f"FAIL: fees.{name} is not callable")
            return False
    print(f"PASS: All {len(expected)} functions found in club_admin.fees")
    return True


def test_main_functions():
    """Test that main module has expected functions."""
    from club_admin import main
    expected = ['run_batch', 'serve', 'main']
    for name in expected:
        if not hasattr(main, name):
            print(f"FAIL: main.{name} not found")
            return False
        func = getattr(main, name)
        if not callable(func):
            print(f"FAIL: main.{name} is not callable")
            return False
    print(f"PASS: All {len(expected)} functions found in club_admin.main")
    return True


def test_member_signature():
    """Test that Member dataclass has all required fields."""
    from club_admin.data_types import Member
    import dataclasses
    fields = {f.name for f in dataclasses.fields(Member)}
    expected = {'member_id', 'first_name', 'last_name', 'birth_date', 'street',
                'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'}
    if expected != fields:
        missing = expected - fields
        extra = fields - expected
        print(f"FAIL: Member fields mismatch. Missing: {missing}, Extra: {extra}")
        return False
    print("PASS: Member has all required fields")
    return True


def test_change_signature():
    """Test that Change dataclass has all required fields."""
    from club_admin.data_types import Change
    import dataclasses
    fields = {f.name for f in dataclasses.fields(Change)}
    expected = {'change_id', 'date', 'member_id', 'field', 'new_value'}
    if expected != fields:
        missing = expected - fields
        extra = fields - expected
        print(f"FAIL: Change fields mismatch. Missing: {missing}, Extra: {extra}")
        return False
    print("PASS: Change has all required fields")
    return True


def test_fee_record_signature():
    """Test that FeeRecord dataclass has all required fields."""
    from club_admin.data_types import FeeRecord
    import dataclasses
    fields = {f.name for f in dataclasses.fields(FeeRecord)}
    expected = {'member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                'discount', 'family_reduction', 'fee'}
    if not expected.issubset(fields):
        missing = expected - fields
        print(f"FAIL: FeeRecord missing fields: {missing}")
        return False
    print("PASS: FeeRecord has all required fields")
    return True


def main() -> int:
    """Run all contract tests."""
    tests = [
        ("Module imports", test_module_imports),
        ("Types dataclasses", test_types_dataclasses),
        ("Config functions", test_config_functions),
        ("IO functions", test_io_functions),
        ("Members functions", test_members_functions),
        ("Fees functions", test_fees_functions),
        ("Main functions", test_main_functions),
        ("Member signature", test_member_signature),
        ("Change signature", test_change_signature),
        ("FeeRecord signature", test_fee_record_signature),
    ]

    passed = 0
    failed = 0
    for name, test_fn in tests:
        try:
            if test_fn():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"FAIL: {name} raised exception: {e}")
            failed += 1

    print(f"\nRESULT passed={passed} failed={failed}")
    return 1 if failed > 0 else 0


if __name__ == '__main__':
    sys.exit(main())
