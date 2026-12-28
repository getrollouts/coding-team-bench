"""
Development tests for T02: Apply member changes (R-10).
These tests verify the apply_changes function.
"""
import pytest
from tests.fixtures import members, changes, config
from clubadmin.changes import apply_changes


class TestApplyChangesBasic:
    """Basic tests for apply_changes."""

    def test_returns_tuple_of_three_lists(self):
        """Test that apply_changes returns a tuple of three lists."""
        updated, rejected, applied = apply_changes(
            members.MEMBERS, changes.CHANGES, config.CONFIG
        )
        assert isinstance(updated, list)
        assert isinstance(rejected, list)
        assert isinstance(applied, list)

    def test_unknown_member_rejected(self):
        """Test that changes for unknown members are rejected."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M9999",
                "field": "street",
                "new_value": "Unknown"
            }
        ]
        _, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        assert len(rejected) == 1
        assert rejected[0]["change_id"] == "1"
        assert rejected[0]["reason"] == "unknown_member"
        assert len(applied) == 0

    def test_unknown_field_rejected(self):
        """Test that changes for unknown fields are rejected."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "invalid_field",
                "new_value": "test"
            }
        ]
        _, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        assert len(rejected) == 1
        assert rejected[0]["change_id"] == "1"
        assert rejected[0]["reason"] == "unknown_field"
        assert len(applied) == 0

    def test_future_change_ignored(self):
        """Test that changes with date > today are ignored."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2027-01-01",
                "member_id": "M0001",
                "field": "street",
                "new_value": "Future St"
            }
        ]
        updated, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        # Change should be ignored entirely
        assert len(rejected) == 0
        assert len(applied) == 0
        # Member should be unchanged
        m0001 = next(m for m in updated if m["member_id"] == "M0001")
        assert m0001["street"] == "Hauptstrasse 1"

    def test_apply_street_change(self):
        """Test that a valid street change is applied."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "street",
                "new_value": "New Street 5"
            }
        ]
        updated, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        assert len(rejected) == 0
        assert len(applied) == 1
        m0001 = next(m for m in updated if m["member_id"] == "M0001")
        assert m0001["street"] == "New Street 5"
        assert applied[0]["old_value"] == "Hauptstrasse 1"
        assert applied[0]["new_value"] == "New Street 5"

    def test_apply_status_change(self):
        """Test that a valid status change is applied."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "status",
                "new_value": "student"
            }
        ]
        updated, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        assert len(rejected) == 0
        assert len(applied) == 1
        m0001 = next(m for m in updated if m["member_id"] == "M0001")
        assert m0001["status"] == "student"

    def test_apply_left_change(self):
        """Test that a valid left change is applied."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "left",
                "new_value": "2026-06-30"
            }
        ]
        updated, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        assert len(rejected) == 0
        assert len(applied) == 1
        m0001 = next(m for m in updated if m["member_id"] == "M0001")
        assert m0001["left"] == "2026-06-30"

    def test_empty_new_value_clears_field(self):
        """Test that empty new_value clears the field."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "email",
                "new_value": ""
            }
        ]
        updated, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        assert len(rejected) == 0
        m0001 = next(m for m in updated if m["member_id"] == "M0001")
        assert m0001["email"] == ""

    def test_changes_sorted_by_date_then_change_id(self):
        """Test that changes are processed in order of date, then change_id."""
        test_changes = [
            {
                "change_id": "2",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "street",
                "new_value": "Street 2"
            },
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "street",
                "new_value": "Street 1"
            },
        ]
        _, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        # Both should be applied (same member, same field)
        assert len(applied) == 2
        # Applied in order: change_id 1 first, then 2
        assert applied[0]["change_id"] == "1"
        assert applied[1]["change_id"] == "2"

    def test_fixture_expected_rejected(self):
        """Test against the fixture expected rejected changes."""
        from tests.fixtures import changes as fixture_changes
        updated, rejected, applied = apply_changes(
            members.MEMBERS, fixture_changes.CHANGES, config.CONFIG
        )
        expected = fixture_changes.EXPECTED_REJECTED
        assert len(rejected) == len(expected)
        for i, (r, e) in enumerate(zip(rejected, expected)):
            assert r["change_id"] == e["change_id"], f"Mismatch at index {i}"
            assert r["member_id"] == e["member_id"], f"Mismatch at index {i}"
            assert r["reason"] == e["reason"], f"Mismatch at index {i}"


class TestApplyChangesEdgeCases:
    """Edge case tests for apply_changes."""

    def test_no_changes(self):
        """Test with no changes provided."""
        updated, rejected, applied = apply_changes(
            members.MEMBERS, [], config.CONFIG
        )
        assert len(rejected) == 0
        assert len(applied) == 0
        assert len(updated) == len(members.MEMBERS)

    def test_no_members(self):
        """Test with no members provided."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "street",
                "new_value": "Test"
            }
        ]
        updated, rejected, applied = apply_changes(
            [], test_changes, config.CONFIG
        )
        assert len(rejected) == 1
        assert rejected[0]["reason"] == "unknown_member"
        assert len(applied) == 0

    def test_member_id_field_rejected(self):
        """Test that changing member_id field is rejected as unknown_field."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "member_id",
                "new_value": "M9999"
            }
        ]
        _, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        assert len(rejected) == 1
        assert rejected[0]["reason"] == "unknown_field"

    def test_multiple_status_changes_same_member(self):
        """Test that multiple status changes result in the latest one."""
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "status",
                "new_value": "student"
            },
            {
                "change_id": "2",
                "date": "2026-06-01",
                "member_id": "M0001",
                "field": "status",
                "new_value": "pensioner"
            }
        ]
        updated, rejected, applied = apply_changes(
            members.MEMBERS, test_changes, config.CONFIG
        )
        assert len(rejected) == 0
        assert len(applied) == 2
        m0001 = next(m for m in updated if m["member_id"] == "M0001")
        assert m0001["status"] == "pensioner"

    def test_original_members_not_modified(self):
        """Test that the original members list is not modified."""
        original_m0001_street = members.MEMBERS[0]["street"]
        test_changes = [
            {
                "change_id": "1",
                "date": "2026-01-01",
                "member_id": "M0001",
                "field": "street",
                "new_value": "Changed"
            }
        ]
        apply_changes(members.MEMBERS, test_changes, config.CONFIG)
        assert members.MEMBERS[0]["street"] == original_m0001_street
