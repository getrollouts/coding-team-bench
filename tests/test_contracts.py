"""Contract tests: verify all module interfaces exist with correct signatures."""
import inspect
import sys
import os

# Add repo root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_changes_module():
    """Test that clubadmin.changes has apply_changes with correct signature."""
    from clubadmin.changes import apply_changes
    sig = inspect.signature(apply_changes)
    params = list(sig.parameters.keys())
    assert params == ["members", "changes", "config"], f"Expected ['members', 'changes', 'config'], got {params}"
    assert "docstring" in apply_changes.__doc__.lower() or len(apply_changes.__doc__) > 10, "Missing docstring"


def test_members_module():
    """Test that clubadmin.members has generate_members_current with correct signature."""
    from clubadmin.members import generate_members_current
    sig = inspect.signature(generate_members_current)
    params = list(sig.parameters.keys())
    assert params == ["members", "deleted_members"], f"Expected ['members', 'deleted_members'], got {params}"
    assert "docstring" in generate_members_current.__doc__.lower() or len(generate_members_current.__doc__) > 10, "Missing docstring"


def test_duplicates_module():
    """Test that clubadmin.duplicates has find_duplicates with correct signature."""
    from clubadmin.duplicates import find_duplicates
    sig = inspect.signature(find_duplicates)
    params = list(sig.parameters.keys())
    assert params == ["members"], f"Expected ['members'], got {params}"
    assert "docstring" in find_duplicates.__doc__.lower() or len(find_duplicates.__doc__) > 10, "Missing docstring"


def test_audit_module():
    """Test that clubadmin.audit has generate_audit with correct signature."""
    from clubadmin.audit import generate_audit
    sig = inspect.signature(generate_audit)
    params = list(sig.parameters.keys())
    assert params == ["applied_changes", "deletions"], f"Expected ['applied_changes', 'deletions'], got {params}"
    assert "docstring" in generate_audit.__doc__.lower() or len(generate_audit.__doc__) > 10, "Missing docstring"


def test_fees_module():
    """Test that clubadmin.fees has compute_fees with correct signature."""
    from clubadmin.fees import compute_fees
    sig = inspect.signature(compute_fees)
    params = list(sig.parameters.keys())
    assert params == ["members", "config", "discounts"], f"Expected ['members', 'config', 'discounts'], got {params}"
    assert "docstring" in compute_fees.__doc__.lower() or len(compute_fees.__doc__) > 10, "Missing docstring"


def test_io_module():
    """Test that clubadmin.io has required functions."""
    from clubadmin import io
    assert hasattr(io, "read_config"), "Missing read_config"
    assert hasattr(io, "read_members"), "Missing read_members"
    assert hasattr(io, "read_changes"), "Missing read_changes"
    assert hasattr(io, "read_discounts"), "Missing read_discounts"
    assert hasattr(io, "write_csv_file"), "Missing write_csv_file"
    assert hasattr(io, "write_json_file"), "Missing write_json_file"
    assert hasattr(io, "round_amount"), "Missing round_amount"
    assert hasattr(io, "format_amount"), "Missing format_amount"


def test_fixtures_load():
    """Test that all fixtures can be imported."""
    from tests.fixtures import config
    assert hasattr(config, "CONFIG"), "Missing CONFIG fixture"
    assert isinstance(config.CONFIG, dict), "CONFIG should be a dict"

    from tests.fixtures import members
    assert hasattr(members, "MEMBERS"), "Missing MEMBERS fixture"
    assert isinstance(members.MEMBERS, list), "MEMBERS should be a list"

    from tests.fixtures import changes
    assert hasattr(changes, "CHANGES"), "Missing CHANGES fixture"
    assert isinstance(changes.CHANGES, list), "CHANGES should be a list"

    from tests.fixtures import discounts
    assert hasattr(discounts, "DISCOUNTS"), "Missing DISCOUNTS fixture"
    assert isinstance(discounts.DISCOUNTS, list), "DISCOUNTS should be a list"

    from tests.fixtures import expected_fees
    assert hasattr(expected_fees, "EXPECTED_FEES_SIMPLE"), "Missing EXPECTED_FEES_SIMPLE fixture"


def test_main_module():
    """Test that clubadmin.main has run_batch and main."""
    from clubadmin import main
    assert hasattr(main, "run_batch"), "Missing run_batch"
    assert hasattr(main, "main"), "Missing main"


def test_design_md_exists():
    """Test that DESIGN.md exists."""
    assert os.path.exists("DESIGN.md"), "DESIGN.md not found"


def test_run_sh_exists():
    """Test that run.sh exists."""
    assert os.path.exists("run.sh"), "run.sh not found"


def test_stub_functions_raise_not_implemented():
    """Test that stub functions raise NotImplementedError when called."""
    from clubadmin.changes import apply_changes
    from clubadmin.members import generate_members_current
    from clubadmin.duplicates import find_duplicates
    from clubadmin.audit import generate_audit
    from clubadmin.fees import compute_fees

    # Verify the source code contains "raise NotImplementedError"
    import inspect
    source_changes = inspect.getsource(apply_changes)
    assert "raise NotImplementedError" in source_changes, "apply_changes should raise NotImplementedError"

    source_members = inspect.getsource(generate_members_current)
    assert "raise NotImplementedError" in source_members, "generate_members_current should raise NotImplementedError"

    source_duplicates = inspect.getsource(find_duplicates)
    assert "raise NotImplementedError" in source_duplicates, "find_duplicates should raise NotImplementedError"

    source_audit = inspect.getsource(generate_audit)
    assert "raise NotImplementedError" in source_audit, "generate_audit should raise NotImplementedError"

    source_fees = inspect.getsource(compute_fees)
    assert "raise NotImplementedError" in source_fees, "compute_fees should raise NotImplementedError"
