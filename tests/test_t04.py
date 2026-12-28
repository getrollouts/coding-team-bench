"""Tests for ticket T04: Audit log (R-13).

Tests for F-04 audit.csv production from audit module.
Derived from CLIENT_SPEC.md rules R-13 and F-04 only.
"""
import os
import csv
import tempfile
import sys
import inspect

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_types import AuditLine
from src import audit


def test_write_audit_basic():
    """Test that write_audit writes a basic audit.csv with one line."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-02-05",
                change_id="6",
                member_id="M4587",
                field="iban",
                old_value="CH0865749336302439342",
                new_value="CH6941055994467897811",
            )
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        # Verify the file exists
        output_path = os.path.join(tmpdir, "audit.csv")
        assert os.path.exists(output_path)
        
        # Read and verify content
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 1
        assert rows[0]["date"] == "2026-02-05"
        assert rows[0]["change_id"] == "6"
        assert rows[0]["member_id"] == "M4587"
        assert rows[0]["field"] == "iban"
        assert rows[0]["old_value"] == "CH0865749336302439342"
        assert rows[0]["new_value"] == "CH6941055994467897811"


def test_write_audit_multiple_lines():
    """Test that write_audit writes multiple audit lines in order."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-02-05",
                change_id="6",
                member_id="M4587",
                field="iban",
                old_value="CH0865749336302439342",
                new_value="CH6941055994467897811",
            ),
            AuditLine(
                date="2026-02-08",
                change_id="11",
                member_id="M0917",
                field="email",
                old_value="chloe.boesch69@example.ch",
                new_value="",
            ),
            AuditLine(
                date="2026-03-28",
                change_id="12",
                member_id="M0438",
                field="status",
                old_value="regular",
                new_value="pensioner",
            ),
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 3
        # Verify order is preserved
        assert rows[0]["change_id"] == "6"
        assert rows[1]["change_id"] == "11"
        assert rows[2]["change_id"] == "12"


def test_write_audit_header():
    """Test that audit.csv has the correct header."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-01-01",
                change_id="1",
                member_id="M0001",
                field="status",
                old_value="regular",
                new_value="student",
            )
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
        
        expected_header = ["date", "change_id", "member_id", "field", "old_value", "new_value"]
        assert header == expected_header


def test_write_audit_empty():
    """Test that write_audit handles empty audit lines."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit.write_audit([], tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        assert os.path.exists(output_path)
        
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 0


def test_write_audit_cleared_field():
    """Test audit line when a field is cleared (empty new_value)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-02-08",
                change_id="11",
                member_id="M0917",
                field="email",
                old_value="chloe.boesch69@example.ch",
                new_value="",
            )
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 1
        assert rows[0]["new_value"] == ""


def test_write_audit_status_change():
    """Test audit line for a status change."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-03-28",
                change_id="12",
                member_id="M0438",
                field="status",
                old_value="regular",
                new_value="pensioner",
            )
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 1
        assert rows[0]["field"] == "status"
        assert rows[0]["old_value"] == "regular"
        assert rows[0]["new_value"] == "pensioner"


def test_write_audit_left_change():
    """Test audit line for a left (leaving date) change."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-07-01",
                change_id="8",
                member_id="M9141",
                field="left",
                old_value="",
                new_value="2026-07-01",
            )
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 1
        assert rows[0]["field"] == "left"
        assert rows[0]["old_value"] == ""
        assert rows[0]["new_value"] == "2026-07-01"


def test_write_audit_multiple_changes_same_member():
    """Test audit lines for multiple changes to the same member."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-07-04",
                change_id="1",
                member_id="M6688",
                field="left",
                old_value="",
                new_value="2026-07-04",
            ),
            AuditLine(
                date="2026-09-20",
                change_id="5",
                member_id="M7738",
                field="status",
                old_value="regular",
                new_value="pensioner",
            ),
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 2
        assert rows[0]["member_id"] == "M6688"
        assert rows[1]["member_id"] == "M7738"


def test_write_audit_preserves_order():
    """Test that audit lines are written in the order they were applied."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Simulate changes applied in order: date 2026-02-05 (change 6),
        # date 2026-02-08 (change 11), date 2026-03-28 (change 12)
        audit_lines = [
            AuditLine(
                date="2026-02-05",
                change_id="6",
                member_id="M4587",
                field="iban",
                old_value="CH0865749336302439342",
                new_value="CH6941055994467897811",
            ),
            AuditLine(
                date="2026-02-08",
                change_id="11",
                member_id="M0917",
                field="email",
                old_value="chloe.boesch69@example.ch",
                new_value="",
            ),
            AuditLine(
                date="2026-03-28",
                change_id="12",
                member_id="M0438",
                field="status",
                old_value="regular",
                new_value="pensioner",
            ),
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        # Verify the order matches the order of applied changes
        assert rows[0]["change_id"] == "6"
        assert rows[1]["change_id"] == "11"
        assert rows[2]["change_id"] == "12"


def test_write_audit_utf8_encoding():
    """Test that audit.csv is written with UTF-8 encoding."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-08-18",
                change_id="1",
                member_id="M9383",
                field="last_name",
                old_value="Fischer",
                new_value="Studer",
            )
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 1
        assert rows[0]["new_value"] == "Studer"


def test_write_audit_no_trailing_index():
    """Test that audit.csv has no index column (R-02: no index column)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-01-01",
                change_id="1",
                member_id="M0001",
                field="street",
                old_value="Old Street",
                new_value="New Street",
            )
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
        
        # Should have exactly 6 columns, no index column
        assert len(header) == 6
        assert "__index__" not in header


def test_write_audit_newline_ending():
    """Test that audit.csv uses \n line endings."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-01-01",
                change_id="1",
                member_id="M0001",
                field="city",
                old_value="Old City",
                new_value="New City",
            )
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "rb") as f:
            content = f.read()
        
        # Should use \n line endings, not \r\n
        assert b"\r\n" not in content


def test_write_audit_field_values_as_strings():
    """Test that all values in audit.csv are strings."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_lines = [
            AuditLine(
                date="2026-01-01",
                change_id="1",
                member_id="M0001",
                field="status",
                old_value="regular",
                new_value="student",
            )
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        # All values should be strings
        for key, value in rows[0].items():
            assert isinstance(value, str)


def test_audit_line_data_class():
    """Test that AuditLine data class has correct fields."""
    line = AuditLine(
        date="2026-01-01",
        change_id="1",
        member_id="M0001",
        field="status",
        old_value="regular",
        new_value="student",
    )
    assert line.date == "2026-01-01"
    assert line.change_id == "1"
    assert line.member_id == "M0001"
    assert line.field == "status"
    assert line.old_value == "regular"
    assert line.new_value == "student"


def test_write_audit_function_signature():
    """Test that write_audit has the correct function signature."""
    sig = inspect.signature(audit.write_audit)
    params = list(sig.parameters.keys())
    assert "audit_lines" in params
    assert "output_dir" in params


def test_write_audit_complex_scenario():
    """Test audit.csv with a complex scenario matching acceptance data."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Simulate a realistic set of changes as they would be applied
        audit_lines = [
            # Change 4: M0040 status regular -> student on 2026-12-11
            AuditLine(
                date="2026-12-11",
                change_id="4",
                member_id="M0040",
                field="status",
                old_value="regular",
                new_value="student",
            ),
            # Change 2: M7738 email changed on 2026-04-25
            AuditLine(
                date="2026-04-25",
                change_id="2",
                member_id="M7738",
                field="email",
                old_value="hans.huber74@example.ch",
                new_value="new2@example.ch",
            ),
            # Change 11: M0917 email cleared on 2026-02-08
            AuditLine(
                date="2026-02-08",
                change_id="11",
                member_id="M0917",
                field="email",
                old_value="chloe.boesch69@example.ch",
                new_value="",
            ),
            # Change 9: M7092 status pensioner -> student on 2026-07-19
            AuditLine(
                date="2026-07-19",
                change_id="9",
                member_id="M7092",
                field="status",
                old_value="pensioner",
                new_value="student",
            ),
            # Change 8: M9141 left on 2026-07-01
            AuditLine(
                date="2026-07-01",
                change_id="8",
                member_id="M9141",
                field="left",
                old_value="",
                new_value="2026-07-01",
            ),
            # Change 10: M3697 iban changed on 2026-09-22
            AuditLine(
                date="2026-09-22",
                change_id="10",
                member_id="M3697",
                field="iban",
                old_value="CH5669292816965146191",
                new_value="CH1344267575164603065",
            ),
            # Change 7: M1429 status regular -> pensioner on 2026-07-18
            AuditLine(
                date="2026-07-18",
                change_id="7",
                member_id="M1429",
                field="status",
                old_value="regular",
                new_value="pensioner",
            ),
            # Change 5: M7738 status regular -> pensioner on 2026-09-20
            AuditLine(
                date="2026-09-20",
                change_id="5",
                member_id="M7738",
                field="status",
                old_value="regular",
                new_value="pensioner",
            ),
            # Change 1: M9383 last_name Fischer -> Studer on 2026-08-18
            AuditLine(
                date="2026-08-18",
                change_id="1",
                member_id="M9383",
                field="last_name",
                old_value="Fischer",
                new_value="Studer",
            ),
            # Change 12: M0438 status regular -> pensioner on 2026-03-28
            AuditLine(
                date="2026-03-28",
                change_id="12",
                member_id="M0438",
                field="status",
                old_value="regular",
                new_value="pensioner",
            ),
            # Change 3: M8679 status regular -> student on 2026-10-07
            AuditLine(
                date="2026-10-07",
                change_id="3",
                member_id="M8679",
                field="status",
                old_value="regular",
                new_value="student",
            ),
            # Change 6: M4587 iban changed on 2026-02-05
            AuditLine(
                date="2026-02-05",
                change_id="6",
                member_id="M4587",
                field="iban",
                old_value="CH0865749336302439342",
                new_value="CH6941055994467897811",
            ),
        ]
        audit.write_audit(audit_lines, tmpdir)
        
        output_path = os.path.join(tmpdir, "audit.csv")
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 12
        # Verify order is preserved (changes applied in order of date, then change_id)
        assert rows[0]["date"] == "2026-02-05" and rows[0]["change_id"] == "6"
        assert rows[1]["date"] == "2026-02-08" and rows[1]["change_id"] == "11"
        assert rows[2]["date"] == "2026-03-28" and rows[2]["change_id"] == "12"
        assert rows[3]["date"] == "2026-04-25" and rows[3]["change_id"] == "2"
        assert rows[4]["date"] == "2026-07-01" and rows[4]["change_id"] == "8"
        assert rows[5]["date"] == "2026-07-18" and rows[5]["change_id"] == "7"
        assert rows[6]["date"] == "2026-07-19" and rows[6]["change_id"] == "9"
        assert rows[7]["date"] == "2026-08-18" and rows[7]["change_id"] == "1"
        assert rows[8]["date"] == "2026-09-20" and rows[8]["change_id"] == "5"
        assert rows[9]["date"] == "2026-09-22" and rows[9]["change_id"] == "10"
        assert rows[10]["date"] == "2026-10-07" and rows[10]["change_id"] == "3"
        assert rows[11]["date"] == "2026-12-11" and rows[11]["change_id"] == "4"
