#!/usr/bin/env python3
"""Tests for ticket T02: Member changes and current member list (R-10, R-11, R-12)."""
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


class TestNormalizeName(unittest.TestCase):
    """Tests for normalize_name (R-11)."""

    def test_basic_name(self):
        self.assertEqual(normalize_name("John"), "john")

    def test_umlaut_ae(self):
        self.assertEqual(normalize_name("Müller"), "mueller")

    def test_umlaut_oe(self):
        self.assertEqual(normalize_name("Bösch"), "boesch")

    def test_umlaut_ue(self):
        self.assertEqual(normalize_name("Lüthi"), "luethi")

    def test_esszett(self):
        self.assertEqual(normalize_name("Straße"), "strasse")

    def test_accents(self):
        self.assertEqual(normalize_name("Renée"), "renee")

    def test_spaces_collapsed(self):
        self.assertEqual(normalize_name("  John   Doe  "), "john doe")

    def test_special_chars(self):
        self.assertEqual(normalize_name("John O'Brien"), "john o brien")

    def test_combined(self):
        self.assertEqual(normalize_name("Renée Müller"), "renee mueller")

    def test_chloe(self):
        self.assertEqual(normalize_name("Chloé"), "chloe")


class TestLevenshteinDistance(unittest.TestCase):
    """Tests for levenshtein_distance."""

    def test_identical(self):
        self.assertEqual(levenshtein_distance("abc", "abc"), 0)

    def test_empty(self):
        self.assertEqual(levenshtein_distance("", "abc"), 3)
        self.assertEqual(levenshtein_distance("abc", ""), 3)

    def test_one_change(self):
        self.assertEqual(levenshtein_distance("cat", "bat"), 1)

    def test_two_changes(self):
        self.assertEqual(levenshtein_distance("cat", "dog"), 3)

    def test_insertion(self):
        self.assertEqual(levenshtein_distance("cat", "cats"), 1)

    def test_deletion(self):
        self.assertEqual(levenshtein_distance("cats", "cat"), 1)

    def test_threshold(self):
        self.assertEqual(levenshtein_distance("mueller", "mueller"), 0)


class TestApplyMemberChanges(unittest.TestCase):
    """Tests for apply_member_changes (R-10)."""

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

    def test_apply_status_change(self):
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="status", new_value="student",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(rejected), 0)
        self.assertEqual(len(audit), 1)
        self.assertEqual(updated[0].status, "student")

    def test_apply_street_change(self):
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="street", new_value="New St",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(updated[0].street, "New St")

    def test_apply_left_change(self):
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="left", new_value="2026-06-01",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(updated[0].left, "2026-06-01")

    def test_unknown_member(self):
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M9999",
                field="status", new_value="regular",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(rejected), 1)
        self.assertEqual(rejected[0].reason, "unknown_member")
        self.assertEqual(len(audit), 0)

    def test_unknown_field(self):
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="unknown_field", new_value="test",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(rejected), 1)
        self.assertEqual(rejected[0].reason, "unknown_field")
        self.assertEqual(len(audit), 0)

    def test_future_change_ignored(self):
        changes = [
            MemberChange(
                change_id="1", date="2027-06-01", member_id="M0001",
                field="status", new_value="student",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(len(rejected), 0)
        self.assertEqual(len(audit), 0)
        self.assertEqual(updated[0].status, "regular")

    def test_empty_new_value_clears_field(self):
        changes = [
            MemberChange(
                change_id="1", date="2026-06-01", member_id="M0001",
                field="iban", new_value="",
            ),
        ]
        updated, rejected, audit = apply_member_changes(self.members, changes, self.today)
        self.assertEqual(updated[0].iban, "")

    def test_sorting_by_date_then_change_id(self):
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
        self.assertEqual(updated[0].street, "Second St")
        self.assertEqual(len(audit), 2)

    def test_multiple_changes_same_member(self):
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
        self.assertEqual(updated[0].street, "Second St")
        self.assertEqual(len(audit), 2)

    def test_no_changes(self):
        updated, rejected, audit = apply_member_changes(self.members, [], self.today)
        self.assertEqual(len(rejected), 0)
        self.assertEqual(len(audit), 0)
        self.assertEqual(len(updated), 2)


class TestDetectDuplicates(unittest.TestCase):
    """Tests for detect_duplicates (R-12)."""

    def test_same_email(self):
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
                city="Shelbyville", email="JOHN@EXAMPLE.COM", iban="CH456",
                family_id="F002", status="student", joined="2021-06-01", left="",
            ),
        ]
        dups = detect_duplicates(members)
        self.assertEqual(len(dups), 1)
        self.assertEqual(dups[0].member_id_a, "M0001")
        self.assertEqual(dups[0].member_id_b, "M0002")
        self.assertEqual(dups[0].reason, "email")

    def test_empty_email_ignored(self):
        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
            Member(
                member_id="M0002", first_name="Jane", last_name="Smith",
                birth_date="1985-05-05", street="Oak St", zip="67890",
                city="Shelbyville", email="", iban="CH456",
                family_id="F002", status="student", joined="2021-06-01", left="",
            ),
        ]
        dups = detect_duplicates(members)
        self.assertEqual(len(dups), 0)

    def test_same_birth_date_similar_names(self):
        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
            Member(
                member_id="M0002", first_name="Jon", last_name="Doe",
                birth_date="1980-01-01", street="Oak St", zip="67890",
                city="Shelbyville", email="jane@example.com", iban="CH456",
                family_id="F002", status="student", joined="2021-06-01", left="",
            ),
        ]
        dups = detect_duplicates(members)
        self.assertEqual(len(dups), 1)
        self.assertEqual(dups[0].reason, "name_birth")

    def test_same_birth_date_different_names(self):
        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
            Member(
                member_id="M0002", first_name="Jane", last_name="Smith",
                birth_date="1980-01-01", street="Oak St", zip="67890",
                city="Shelbyville", email="jane@example.com", iban="CH456",
                family_id="F002", status="student", joined="2021-06-01", left="",
            ),
        ]
        dups = detect_duplicates(members)
        self.assertEqual(len(dups), 0)

    def test_email_wins_over_name_birth(self):
        members = [
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
            Member(
                member_id="M0002", first_name="Jon", last_name="Doe",
                birth_date="1980-01-01", street="Oak St", zip="67890",
                city="Shelbyville", email="JOHN@EXAMPLE.COM", iban="CH456",
                family_id="F002", status="student", joined="2021-06-01", left="",
            ),
        ]
        dups = detect_duplicates(members)
        self.assertEqual(len(dups), 1)
        self.assertEqual(dups[0].reason, "email")

    def test_sorted_output(self):
        members = [
            Member(
                member_id="M0003", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
            Member(
                member_id="M0001", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="JOHN@EXAMPLE.COM", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
            Member(
                member_id="M0002", first_name="John", last_name="Doe",
                birth_date="1980-01-01", street="Main St", zip="12345",
                city="Springfield", email="john@example.com", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left="",
            ),
        ]
        dups = detect_duplicates(members)
        self.assertEqual(len(dups), 3)
        self.assertEqual(dups[0].member_id_a, "M0001")
        self.assertEqual(dups[0].member_id_b, "M0002")

    def test_no_duplicates(self):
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
                family_id="F002", status="student", joined="2021-06-01", left="",
            ),
        ]
        dups = detect_duplicates(members)
        self.assertEqual(len(dups), 0)


class TestAnonymizeDeletedMember(unittest.TestCase):
    """Tests for anonymize_deleted_member (R-91)."""

    def test_anonymize(self):
        member = Member(
            member_id="M0001", first_name="John", last_name="Doe",
            birth_date="1980-01-01", street="Main St", zip="12345",
            city="Springfield", email="john@example.com", iban="CH123",
            family_id="F001", status="regular", joined="2020-01-01", left="2026-01-01",
        )
        anon = anonymize_deleted_member(member)
        self.assertEqual(anon.member_id, "M0001")
        self.assertEqual(anon.first_name, "deleted")
        self.assertEqual(anon.last_name, "")
        self.assertEqual(anon.birth_date, "")
        self.assertEqual(anon.street, "")
        self.assertEqual(anon.zip, "")
        self.assertEqual(anon.city, "")
        self.assertEqual(anon.email, "")
        self.assertEqual(anon.iban, "")
        self.assertEqual(anon.family_id, "F001")
        self.assertEqual(anon.status, "regular")
        self.assertEqual(anon.joined, "2020-01-01")
        self.assertEqual(anon.left, "2026-01-01")


def run():
    """Run all tests for T02."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestNormalizeName)
    suite.addTests(loader.loadTestsFromTestCase(TestLevenshteinDistance))
    suite.addTests(loader.loadTestsFromTestCase(TestApplyMemberChanges))
    suite.addTests(loader.loadTestsFromTestCase(TestDetectDuplicates))
    suite.addTests(loader.loadTestsFromTestCase(TestAnonymizeDeletedMember))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.failures or result.errors:
        sys.exit(1)


if __name__ == "__main__":
    run()
