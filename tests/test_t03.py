#!/usr/bin/env python3
"""Tests for ticket T03: Audit log (R-13)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.data_types import Member, MemberChange, RejectedChange, AuditEntry, Duplicate
from clubadmin.members import (
    apply_member_changes,
    detect_duplicates,
    normalize_name,
    levenshtein_distance,
    anonymize_deleted_member,
)


class TestAuditLog(unittest.TestCase):
    """Tests for audit logging (R-13, F-04)."""

    def setUp(self):
        self.members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
            Member(
                member_id="M0002", first_name="Jane", last_name="Smith",
                birth_date="1985-05-05", street="Oak St", zip="67890",
                city="Shelbyville", email="jane@example.com", iban="CH456",
                family_id="F001", status="student", joined="2021-06-01", left="",
            ),
        ]
        self.today = "2026-12-15"

    def test_single_change_creates_audit_entry(self):
        """A single applied change produces one audit entry."""
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="street", new_value="New St",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(audit), 1)
        entry = audit[0]
        self.assertEqual(entry.date, "2026-06-01")
        self.assertEqual(entry.change_id, "1")
        self.assertEqual(entry.member_id, "M0001")
        self.assertEqual(entry.field, "street")
        self.assertEqual(entry.old_value, "Main St")
        self.assertEqual(entry.new_value, "New St")

    def test_multiple_changes_produce_multiple_audit_entries(self):
        """Multiple applied changes produce multiple audit entries."""
        changes = [
            MemberChange(
                change_id="1", date="2026-01-01", member_id="M0001",
                field="street", new_value="First St",
            ),
            MemberChange(
                change_id="2", date="2026-06-01", member_id="M0001",
                field="street", new_value="Second St",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(audit), 2)
        self.assertEqual(audit[0].change_id, "1")
        self.assertEqual(audit[1].change_id, "2")

    def test_audit_entries_in_order_of_application(self):
        """Audit entries are in the order changes were applied (by date, then change_id)."""
        changes = [
            MemberChange(
                change_id="2", date="2026-06-01", member_id="M0001",
                field="street", new_value="Second St",
            ),
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="street", new_value="First St",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(audit), 2)
        # First applied: change_id=1 (earlier in sort order)
        self.assertEqual(audit[0].change_id, "1")
        # Second applied: change_id=2
        self.assertEqual(audit[1].change_id, "2")

    def test_audit_for_status_change(self):
        """Status changes are logged in audit."""
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="status", new_value="student",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(audit), 1)
        self.assertEqual(audit[0].field, "status")
        self.assertEqual(audit[0].old_value, "regular")
        self.assertEqual(audit[0].new_value, "student")

    def test_audit_for_left_change(self):
        """Left date changes are logged in audit."""
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="left", new_value="2026-06-01",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(audit), 1)
        self.assertEqual(audit[0].field, "left")
        self.assertEqual(audit[0].old_value, "")
        self.assertEqual(audit[0].new_value, "2026-06-01")

    def test_audit_for_empty_value_clearing(self):
        """Clearing a field (empty new_value) is logged in audit."""
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="iban", new_value="",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(audit), 1)
        self.assertEqual(audit[0].field, "iban")
        self.assertEqual(audit[0].old_value, "CH123")
        self.assertEqual(audit[0].new_value, "")

    def test_no_audit_for_rejected_changes(self):
        """Rejected changes (unknown_member, unknown_field) do not produce audit entries."""
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M9999",
                field="status", new_value="regular",
            ),
            MemberChange(
                change_id="2", date="2026-06-01", member_id="M0001",
                field="invalid_field", new_value="test",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(rejected), 2)
        self.assertEqual(len(audit), 0)

    def test_no_audit_for_future_changes(self):
        """Future changes (date > today) are ignored and produce no audit entries."""
        changes = [
            MemberChange(
                change_id="1", date="2027-06-01", member_id="M0001",
                field="status", new_value="student",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(rejected), 0)
        self.assertEqual(len(audit), 0)

    def test_audit_for_different_members(self):
        """Changes to different members all produce audit entries."""
        changes = [
            MemberChange(
                change_id="1", date="2026-01-01", member_id="M0001",
                field="street", new_value="New St",
            ),
            MemberChange(
                change_id="2", date="2026-02-01", member_id="M0002",
                field="city", new_value="New City",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(audit), 2)
        self.assertEqual(audit[0].member_id, "M0001")
        self.assertEqual(audit[1].member_id, "M0002")

    def test_no_changes_no_audit(self):
        """No changes means no audit entries."""
        updated, rejected, audit = apply_member_changes(self.members, [], self.today)
        self.assertEqual(len(audit), 0)

    def test_audit_entry_type(self):
        """Audit entries are AuditEntry dataclass instances."""
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="street", new_value="New St",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertIsInstance(audit[0], AuditEntry)

    def test_audit_date_matches_change_date(self):
        """The audit date is the change date."""
        changes = [
            MemberChange(
                change_id="1", date="2026-03-15", member_id="M0001",
                field="street", new_value="New St",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(audit[0].date, "2026-03-15")

    def test_change_id_same_as_change_id(self):
        """The change_id in audit matches the change_id from the change."""
        changes = [
            MemberChange(
                change_id="abc123", date="2026-06-01", member_id="M0001",
                field="street", new_value="New St",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(audit[0].change_id, "abc123")


class TestWriteAudit(unittest.TestCase):
    """Tests for write_audit function."""

    def test_write_audit_format(self):
        """write_audit writes correct CSV format."""
        from clubadmin.main import write_audit
        import tempfile
        import os

        audit_entries = [
            AuditEntry(
                date="2026-01-01", change_id="1", member_id="M0001",
                field="street", old_value="Old St", new_value="New St",
            ),
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "audit.csv")
            write_audit(audit_entries, path)
            with open(path, "r") as f:
                content = f.read()

            lines = content.strip().split("\n")
            self.assertEqual(lines[0], "date,change_id,member_id,field,old_value,new_value")
            self.assertEqual(len(lines), 2)
            self.assertEqual(lines[1], "2026-01-01,1,M0001,street,Old St,New St")

    def test_write_audit_empty(self):
        """write_audit with empty list writes only header."""
        from clubadmin.main import write_audit
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "audit.csv")
            write_audit([], path)
            with open(path, "r") as f:
                content = f.read()

            lines = content.strip().split("\n")
            self.assertEqual(lines[0], "date,change_id,member_id,field,old_value,new_value")
            self.assertEqual(len(lines), 1)


class TestAuditOrderWithMultipleDates(unittest.TestCase):
    """Tests for audit ordering with changes on different dates."""

    def test_changes_ordered_by_date_then_change_id(self):
        """Changes are applied and logged in order of date, then change_id."""
        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
        ]
        today = "2026-12-15"

        changes = [
            MemberChange(
                change_id="3", date="2026-03-01", member_id="M0001",
                field="street", new_value="Third St",
            ),
            MemberChange(
                change_id="1", date="2026-01-01", member_id="M0001",
                field="street", new_value="First St",
            ),
            MemberChange(
                change_id="2", date="2026-01-01", member_id="M0001",
                field="street", new_value="Second St",
            ),
        ]
        updated, rejected, audit = apply_member_changes(members, changes, today)

        # Should be applied in order: 1, 2, 3
        self.assertEqual(len(audit), 3)
        self.assertEqual(audit[0].change_id, "1")
        self.assertEqual(audit[1].change_id, "2")
        self.assertEqual(audit[2].change_id, "3")
        # Final value should be "Third St"
        self.assertEqual(updated[0].street, "Third St")


class TestAuditStatusChangeBehavior(unittest.TestCase):
    """Tests for status change audit logging (R-10 special case)."""

    def test_status_change_logged(self):
        """Status changes are logged in audit with old and new values."""
        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
        ]
        today = "2026-12-15"

        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="status", new_value="student",
            ),
        ]
        updated, rejected, audit = apply_member_changes(members, changes, today)

        self.assertEqual(len(audit), 1)
        self.assertEqual(audit[0].field, "status")
        self.assertEqual(audit[0].old_value, "regular")
        self.assertEqual(audit[0].new_value, "student")
        self.assertEqual(updated[0].status, "student")

    def test_same_status_change_logged(self):
        """Even if status is unchanged, the change is still logged."""
        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
        ]
        today = "2026-12-15"

        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="status", new_value="regular",
            ),
        ]
        updated, rejected, audit = apply_member_changes(members, changes, today)

        self.assertEqual(len(audit), 1)
        self.assertEqual(audit[0].old_value, "regular")
        self.assertEqual(audit[0].new_value, "regular")


def run():
    """Run all tests for T03."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestAuditLog))
    suite.addTests(loader.loadTestsFromTestCase(TestWriteAudit))
    suite.addTests(loader.loadTestsFromTestCase(TestAuditOrderWithMultipleDates))
    suite.addTests(loader.loadTestsFromTestCase(TestAuditStatusChangeBehavior))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.failures or result.errors:
        sys.exit(1)


if __name__ == "__main__":
    run()
