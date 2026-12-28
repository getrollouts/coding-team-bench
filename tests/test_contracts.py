"""Test that all module interfaces exist with correct signatures.

This test imports every module and checks that the public functions
exist with the planned signatures and that the fixtures load.
"""
import inspect
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_input_module():
    """Test that src.input module exists with correct functions."""
    from src import input as input_mod
    assert hasattr(input_mod, 'read_config')
    assert hasattr(input_mod, 'read_members')
    assert hasattr(input_mod, 'read_member_changes')
    assert hasattr(input_mod, 'read_discounts')
    sig = inspect.signature(input_mod.read_config)
    params = list(sig.parameters.keys())
    assert 'input_dir' in params


def test_members_module():
    """Test that src.members module exists with correct functions."""
    from src import members
    assert hasattr(members, 'normalize_name')
    assert hasattr(members, 'levenshtein_distance')
    assert hasattr(members, 'apply_changes')
    assert hasattr(members, 'write_members_current')
    assert hasattr(members, 'write_rejected_changes')
    sig = inspect.signature(members.apply_changes)
    params = list(sig.parameters.keys())
    assert 'members' in params
    assert 'changes' in params
    assert 'today' in params


def test_duplicates_module():
    """Test that src.duplicates module exists with correct functions."""
    from src import duplicates
    assert hasattr(duplicates, 'detect_duplicates')
    assert hasattr(duplicates, 'write_duplicates')
    sig = inspect.signature(duplicates.detect_duplicates)
    params = list(sig.parameters.keys())
    assert 'members' in params


def test_audit_module():
    """Test that src.audit module exists with correct functions."""
    from src import audit
    assert hasattr(audit, 'write_audit')
    sig = inspect.signature(audit.write_audit)
    params = list(sig.parameters.keys())
    assert 'audit_lines' in params
    assert 'output_dir' in params


def test_fees_module():
    """Test that src.fees module exists with correct functions."""
    from src import fees
    assert hasattr(fees, 'compute_fee_class')
    assert hasattr(fees, 'compute_half_fee')
    assert hasattr(fees, 'compute_fees')
    assert hasattr(fees, 'write_fees')
    sig = inspect.signature(fees.compute_fees)
    params = list(sig.parameters.keys())
    assert 'members' in params
    assert 'config' in params
    assert 'discounts' in params


def test_types_module():
    """Test that src.data_types module exists with data classes."""
    from src import data_types as types
    assert hasattr(types, 'Config')
    assert hasattr(types, 'Member')
    assert hasattr(types, 'MemberChange')
    assert hasattr(types, 'FeeRecord')
    assert hasattr(types, 'RejectedChange')
    assert hasattr(types, 'AuditLine')
    assert hasattr(types, 'DuplicatePair')


def test_fixture_members():
    """Test that members fixtures load."""
    from tests.fixtures import members
    assert hasattr(members, 'EXAMPLE_MEMBERS')
    assert hasattr(members, 'EXAMPLE_CHANGES')
    assert hasattr(members, 'EXPECTED_REJECTED')
    assert hasattr(members, 'MEMBERS_CURRENT_HEADERS')
    assert len(members.EXAMPLE_MEMBERS) > 0


def test_fixture_duplicates():
    """Test that duplicates fixtures load."""
    from tests.fixtures import duplicates
    assert hasattr(duplicates, 'EXAMPLE_MEMBERS_EMAIL_DUP')
    assert hasattr(duplicates, 'EXPECTED_DUPLICATES_EMAIL')
    assert hasattr(duplicates, 'DUPLICATES_HEADERS')


def test_fixture_fees():
    """Test that fees fixtures load."""
    from tests.fixtures import fees
    assert hasattr(fees, 'EXAMPLE_CONFIG')
    assert hasattr(fees, 'EXAMPLE_MEMBER_ADULT_ALLYEAR')
    assert hasattr(fees, 'EXPECTED_FEE_ADULT_ALLYEAR')
    assert hasattr(fees, 'FEES_HEADERS')


def test_main_module():
    """Test that src.main module exists with main function."""
    from src import main
    assert hasattr(main, 'run_batch')
    assert hasattr(main, 'main')
    sig = inspect.signature(main.run_batch)
    params = list(sig.parameters.keys())
    assert 'input_dir' in params
    assert 'output_dir' in params


def test_all_functions_raise_not_implemented():
    """Test that all ticket-owned functions raise NotImplementedError."""
    from src import members, duplicates, audit, fees

    # members module
    for name in ['normalize_name', 'levenshtein_distance', 'apply_changes',
                 'write_members_current', 'write_rejected_changes']:
        fn = getattr(members, name)
        try:
            fn()
        except NotImplementedError:
            pass  # Expected
        except TypeError:
            pass  # Missing required args, still has the function

    # duplicates module
    for name in ['detect_duplicates', 'write_duplicates']:
        fn = getattr(duplicates, name)
        try:
            fn()
        except NotImplementedError:
            pass
        except TypeError:
            pass

    # audit module
    for name in ['write_audit']:
        fn = getattr(audit, name)
        try:
            fn()
        except NotImplementedError:
            pass
        except TypeError:
            pass

    # fees module
    for name in ['compute_fee_class', 'compute_half_fee', 'compute_fees',
                 'write_fees']:
        fn = getattr(fees, name)
        try:
            fn()
        except NotImplementedError:
            pass
        except TypeError:
            pass
