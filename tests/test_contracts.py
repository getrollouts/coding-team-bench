"""Contract tests: verify all module functions exist with correct signatures and fixtures load.

Each test is a module-level function with no required arguments.
"""
import inspect
import sys
import os

# Ensure clubadmin is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_members_module_exists():
    import clubadmin.members
    assert clubadmin.members is not None


def test_members_apply_changes_signature():
    import clubadmin.members
    sig = inspect.signature(clubadmin.members.apply_changes)
    params = list(sig.parameters.keys())
    assert "members_df" in params
    assert "changes_df" in params
    assert "today" in params
    assert "config" in params


def test_members_fixtures_load():
    from tests.fixtures.members import members_input, changes_input, expected_rejected
    assert members_input is not None
    assert changes_input is not None
    assert expected_rejected is not None


def test_members_apply_changes_raises():
    import clubadmin.members
    try:
        clubadmin.members.apply_changes(None, None, "", {})
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_audit_module_exists():
    import clubadmin.audit
    assert clubadmin.audit is not None


def test_audit_write_audit_signature():
    import clubadmin.audit
    sig = inspect.signature(clubadmin.audit.write_audit)
    params = list(sig.parameters.keys())
    assert "applied_changes" in params
    assert "deleted_members" in params
    assert "today" in params


def test_audit_fixtures_load():
    from tests.fixtures.audit import applied_changes, deleted_members, expected_audit
    assert applied_changes is not None
    assert deleted_members is not None
    assert expected_audit is not None


def test_audit_write_audit_raises():
    import clubadmin.audit
    try:
        clubadmin.audit.write_audit([], [], "")
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_output_module_exists():
    import clubadmin.output
    assert clubadmin.output is not None


def test_output_write_members_current_signature():
    import clubadmin.output
    sig = inspect.signature(clubadmin.output.write_members_current)
    params = list(sig.parameters.keys())
    assert "members_df" in params
    assert "deleted_members" in params


def test_output_fixtures_load():
    from tests.fixtures.output import members_after_changes, deleted_members, expected_members_current
    assert members_after_changes is not None
    assert deleted_members is not None
    assert expected_members_current is not None


def test_output_write_members_current_raises():
    import clubadmin.output
    try:
        clubadmin.output.write_members_current(None, [])
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_duplicates_module_exists():
    import clubadmin.duplicates
    assert clubadmin.duplicates is not None


def test_duplicates_find_duplicates_signature():
    import clubadmin.duplicates
    sig = inspect.signature(clubadmin.duplicates.find_duplicates)
    params = list(sig.parameters.keys())
    assert "members_df" in params


def test_duplicates_fixtures_load():
    from tests.fixtures.duplicates import members_for_duplicates, expected_duplicates
    assert members_for_duplicates is not None
    assert expected_duplicates is not None


def test_duplicates_find_duplicates_raises():
    import clubadmin.duplicates
    try:
        clubadmin.duplicates.find_duplicates(None)
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_fee_class_module_exists():
    import clubadmin.fee_class
    assert clubadmin.fee_class is not None


def test_fee_class_compute_fee_class_signature():
    import clubadmin.fee_class
    sig = inspect.signature(clubadmin.fee_class.compute_fee_class)
    params = list(sig.parameters.keys())
    assert "member" in params
    assert "date" in params


def test_fee_class_fixtures_load():
    from tests.fixtures.fee_class import member_regular, member_honorary, expected_regular, expected_honorary
    assert member_regular is not None
    assert member_honorary is not None
    assert expected_regular is not None
    assert expected_honorary is not None


def test_fee_class_compute_fee_class_raises():
    import clubadmin.fee_class
    try:
        clubadmin.fee_class.compute_fee_class({}, "")
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_half_fees_module_exists():
    import clubadmin.half_fees
    assert clubadmin.half_fees is not None


def test_half_fees_compute_half_fees_signature():
    import clubadmin.half_fees
    sig = inspect.signature(clubadmin.half_fees.compute_half_fees)
    params = list(sig.parameters.keys())
    assert "member" in params
    assert "year" in params
    assert "config" in params


def test_half_fees_fixtures_load():
    from tests.fixtures.half_fees import member_full_year, config, expected_full_year
    assert member_full_year is not None
    assert config is not None
    assert expected_full_year is not None


def test_half_fees_compute_half_fees_raises():
    import clubadmin.half_fees
    try:
        clubadmin.half_fees.compute_half_fees({}, 2026, {})
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_fees_module_exists():
    import clubadmin.fees
    assert clubadmin.fees is not None


def test_fees_compute_fees_signature():
    import clubadmin.fees
    sig = inspect.signature(clubadmin.fees.compute_fees)
    params = list(sig.parameters.keys())
    assert "members_df" in params
    assert "year" in params
    assert "config" in params
    assert "discounts_df" in params


def test_fees_fixtures_load():
    from tests.fixtures.fees import members_for_fees, config, discounts_empty, expected_columns
    assert members_for_fees is not None
    assert config is not None
    assert discounts_empty is not None
    assert expected_columns is not None


def test_fees_compute_fees_raises():
    import clubadmin.fees
    try:
        clubadmin.fees.compute_fees(None, 2026, {}, None)
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass
