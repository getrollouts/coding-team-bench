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


class TestDeletionAuditEntry(unittest.TestCase):
    """Tests for deletion audit entries (R-91, R-13)."""

    def test_deletion_audit_entry(self):
        """A deleted member produces an audit entry with field='*' and new_value='deleted'."""
        from clubadmin.privacy import process_privacy_requests
        from clubadmin.data_types import AuditEntry

        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="2025-12-31",
            ),
        ]
        audit_entries = []
        requests = [
            {"request_id": "R001", "date": "2026-12-15", "member_id": "M0001", "type": "delete"},
        ]

        privacy_log, updated_members, all_audit = process_privacy_requests(
            requests, members, audit_entries
        )

        # Find the deletion audit entry
        deletion_entries = [e for e in all_audit if e.field == "*" and e.new_value == "deleted"]
        self.assertEqual(len(deletion_entries), 1)
        entry = deletion_entries[0]
        self.assertEqual(entry.date, "2026-12-15")
        self.assertEqual(entry.change_id, "R001")
        self.assertEqual(entry.member_id, "M0001")
        self.assertEqual(entry.field, "*")
        self.assertEqual(entry.old_value, "")
        self.assertEqual(entry.new_value, "deleted")

    def test_deletion_audit_entry_type(self):
        """Deletion audit entries are AuditEntry instances."""
        from clubadmin.privacy import process_privacy_requests
        from clubadmin.data_types import AuditEntry

        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="2025-12-31",
            ),
        ]

        privacy_log, updated_members, all_audit = process_privacy_requests(
            [{"request_id": "R001", "date": "2026-12-15", "member_id": "M0001", "type": "delete"}],
            members, []
        )

        deletion_entries = [e for e in all_audit if e.field == "*" and e.new_value == "deleted"]
        self.assertTrue(all(isinstance(e, AuditEntry) for e in deletion_entries))

    def test_deletion_refused_when_member_not_left(self):
        """Deletion is refused if member has not left (left is empty)."""
        from clubadmin.privacy import process_privacy_requests

        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
        ]

        privacy_log, updated_members, all_audit = process_privacy_requests(
            [{"request_id": "R001", "date": "2026-12-15", "member_id": "M0001", "type": "delete"}],
            members, []
        )

        self.assertEqual(len(privacy_log), 1)
        self.assertEqual(privacy_log[0]["result"], "refused")
        # No deletion audit entry
        deletion_entries = [e for e in all_audit if e.field == "*" and e.new_value == "deleted"]
        self.assertEqual(len(deletion_entries), 0)

    def test_deletion_refused_when_left_date_after_request(self):
        """Deletion is refused if member left after the request date."""
        from clubadmin.privacy import process_privacy_requests

        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="2026-12-31",
            ),
        ]

        privacy_log, updated_members, all_audit = process_privacy_requests(
            [{"request_id": "R001", "date": "2026-12-15", "member_id": "M0001", "type": "delete"}],
            members, []
        )

        self.assertEqual(len(privacy_log), 1)
        self.assertEqual(privacy_log[0]["result"], "refused")

    def test_deletion_refused_with_open_items(self):
        """Deletion is refused if member has open items."""
        from clubadmin.data_types import OpenItem
        from clubadmin.privacy import process_privacy_requests
        from decimal import Decimal

        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="2025-12-31",
            ),
        ]
        open_items = [
            OpenItem(
                member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                amount_original=Decimal("100"), amount_open=Decimal("50"),
            ),
        ]

        privacy_log, updated_members, all_audit = process_privacy_requests(
            [{"request_id": "R001", "date": "2026-12-15", "member_id": "M0001", "type": "delete"}],
            members, [], open_items=open_items
        )

        self.assertEqual(len(privacy_log), 1)
        self.assertEqual(privacy_log[0]["result"], "refused")

    def test_deletion_anonymizes_member(self):
        """A deleted member is anonymized (first_name='deleted', other PII cleared)."""
        from clubadmin.privacy import process_privacy_requests

        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="2025-12-31",
            ),
        ]

        privacy_log, updated_members, all_audit = process_privacy_requests(
            [{"request_id": "R001", "date": "2026-12-15", "member_id": "M0001", "type": "delete"}],
            members, []
        )

        self.assertEqual(len(updated_members), 1)
        m = updated_members[0]
        self.assertEqual(m.first_name, "deleted")
        self.assertEqual(m.last_name, "")
        self.assertEqual(m.birth_date, "")
        self.assertEqual(m.street, "")
        self.assertEqual(m.zip, "")
        self.assertEqual(m.city, "")
        self.assertEqual(m.email, "")
        self.assertEqual(m.iban, "")
        self.assertEqual(m.family_id, "F001")
        self.assertEqual(m.status, "regular")
        self.assertEqual(m.joined, "2020-01-01")
        self.assertEqual(m.left, "2025-12-31")


class TestAuditOrderWithDeletions(unittest.TestCase):
    """Tests for audit ordering: changes before deletions (R-13)."""

    def test_deletions_after_changes(self):
        """Deletion audit entries appear after all change audit entries."""
        from clubadmin.privacy import process_privacy_requests
        from clubadmin.members import apply_member_changes

        members = [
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
                family_id="F001", status="regular", joined="2020-01-01", left="2025-12-31",
            ),
        ]
        today = "2026-12-15"

        # Apply a member change
        changes = [
            MemberChange(
                change_id="C01", date="2026-06-01", member_id="M0001",
                field="street", new_value="New St",
            ),
        ]
        updated_members, rejected, audit_entries = apply_member_changes(
            members, changes, today
        )

        # Now process a deletion
        requests = [
            {"request_id": "R001", "date": "2026-12-15", "member_id": "M0002", "type": "delete"},
        ]
        privacy_log, final_members, all_audit = process_privacy_requests(
            requests, updated_members, audit_entries
        )

        # Check ordering: all change entries before all deletion entries
        change_indices = []
        deletion_indices = []
        for i, entry in enumerate(all_audit):
            if entry.field != "*" and entry.new_value != "deleted":
                change_indices.append(i)
            elif entry.field == "*" and entry.new_value == "deleted":
                deletion_indices.append(i)

        if change_indices and deletion_indices:
            # Last change index must be before first deletion index
            self.assertLess(max(change_indices), min(deletion_indices))

        # Verify specific entries
        self.assertEqual(len(audit_entries), 1)  # One change
        self.assertEqual(len(all_audit), 2)  # One change + one deletion
        self.assertEqual(all_audit[0].change_id, "C01")  # Change first
        self.assertEqual(all_audit[1].field, "*")  # Deletion second
        self.assertEqual(all_audit[1].new_value, "deleted")

    def test_multiple_changes_then_deletions(self):
        """Multiple changes followed by multiple deletions maintain correct order."""
        from clubadmin.privacy import process_privacy_requests
        from clubadmin.members import apply_member_changes

        members = [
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
                family_id="F001", status="regular", joined="2020-01-01", left="2025-12-31",
            ),
            Member(
                member_id="M0003", first_name="Bob", last_name="Jones",
                birth_date="1990-03-15", street="Elm St", zip="11111",
                city="Capital", email="bob@example.com", iban="CH789",
                family_id="F002", status="regular", joined="2021-06-01", left="2025-06-30",
            ),
        ]
        today = "2026-12-15"

        # Apply two changes
        changes = [
            MemberChange(
                change_id="C01", date="2026-01-01", member_id="M0001",
                field="street", new_value="New St",
            ),
            MemberChange(
                change_id="C02", date="2026-06-01", member_id="M0001",
                field="city", new_value="New City",
            ),
        ]
        updated_members, rejected, audit_entries = apply_member_changes(
            members, changes, today
        )

        # Delete two members
        requests = [
            {"request_id": "R001", "date": "2026-12-15", "member_id": "M0002", "type": "delete"},
            {"request_id": "R002", "date": "2026-12-15", "member_id": "M0003", "type": "delete"},
        ]
        privacy_log, final_members, all_audit = process_privacy_requests(
            requests, updated_members, audit_entries
        )

        self.assertEqual(len(all_audit), 4)  # 2 changes + 2 deletions
        self.assertEqual(all_audit[0].change_id, "C01")
        self.assertEqual(all_audit[1].change_id, "C02")
        self.assertEqual(all_audit[2].field, "*")
        self.assertEqual(all_audit[3].field, "*")
        # All deletions come after all changes
        for i in range(2, 4):
            self.assertEqual(all_audit[i].new_value, "deleted")


def run():
    """Run all tests for T03."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestAuditLog))
    suite.addTests(loader.loadTestsFromTestCase(TestWriteAudit))
    suite.addTests(loader.loadTestsFromTestCase(TestAuditOrderWithMultipleDates))
    suite.addTests(loader.loadTestsFromTestCase(TestAuditStatusChangeBehavior))
    suite.addTests(loader.loadTestsFromTestCase(TestDeletionAuditEntry))
    suite.addTests(loader.loadTestsFromTestCase(TestAuditOrderWithDeletions))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.failures or result.errors:
        sys.exit(1)


if __name__ == "__main__":
    run()
