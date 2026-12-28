"""Development tests for T06: Fee class computation (R-20)."""

import pytest
from clubadmin.fee_class import compute_fee_class


class TestComputeFeeClass:
    """Tests for compute_fee_class based on R-20."""

    def test_honorary_status(self):
        """R-20: honorary status -> honorary regardless of age."""
        member = {
            "member_id": "M0001",
            "first_name": "Bob",
            "last_name": "Meyer",
            "birth_date": "1950-01-01",
            "status": "honorary",
        }
        assert compute_fee_class(member, "2026-06-15") == "honorary"

    def test_regular_adult(self):
        """R-20: regular, 18+, not student/pensioner -> adult."""
        member = {
            "member_id": "M0002",
            "first_name": "Alice",
            "last_name": "Schmid",
            "birth_date": "1990-05-15",
            "status": "regular",
        }
        assert compute_fee_class(member, "2026-06-15") == "adult"

    def test_student_status(self):
        """R-20: student status -> student (if not youth)."""
        member = {
            "member_id": "M0003",
            "first_name": "Carol",
            "last_name": "Weber",
            "birth_date": "2005-06-01",
            "status": "student",
        }
        assert compute_fee_class(member, "2026-06-15") == "student"

    def test_pensioner_status(self):
        """R-20: pensioner status -> pensioner."""
        member = {
            "member_id": "M0004",
            "first_name": "David",
            "last_name": "Fischer",
            "birth_date": "1960-03-10",
            "status": "pensioner",
        }
        assert compute_fee_class(member, "2026-06-15") == "pensioner"

    def test_youth_boundary_before_birthday(self):
        """R-20: age < 18 before birthday -> youth."""
        member = {
            "member_id": "M0005",
            "first_name": "Eve",
            "last_name": "Huber",
            "birth_date": "2008-11-08",
            "status": "regular",
        }
        # On 2026-11-07, age is 17 -> youth
        assert compute_fee_class(member, "2026-11-07") == "youth"

    def test_youth_boundary_on_birthday(self):
        """R-20: age = 18 on birthday -> adult."""
        member = {
            "member_id": "M0005",
            "first_name": "Eve",
            "last_name": "Huber",
            "birth_date": "2008-11-08",
            "status": "regular",
        }
        # On 2026-11-08, age is 18 -> adult
        assert compute_fee_class(member, "2026-11-08") == "adult"

    def test_pensioner_by_age(self):
        """R-20: regular status, age >= 65 -> pensioner."""
        member = {
            "member_id": "M0006",
            "first_name": "Frank",
            "last_name": "Gross",
            "birth_date": "1960-01-01",
            "status": "regular",
        }
        assert compute_fee_class(member, "2026-06-15") == "pensioner"

    def test_pensioner_status_young(self):
        """R-20: pensioner status, age < 18 -> youth (youth check before pensioner)."""
        member = {
            "member_id": "M0007",
            "first_name": "Grace",
            "last_name": "Jung",
            "birth_date": "2010-06-15",
            "status": "pensioner",
        }
        assert compute_fee_class(member, "2026-06-15") == "youth"

    def test_student_status_old(self):
        """R-20: student status, age >= 65 -> student."""
        member = {
            "member_id": "M0008",
            "first_name": "Hans",
            "last_name": "Klein",
            "birth_date": "1960-01-01",
            "status": "student",
        }
        assert compute_fee_class(member, "2026-06-15") == "student"

    def test_exactly_65_birthday(self):
        """R-20: exactly 65 on birthday -> pensioner."""
        member = {
            "member_id": "M0009",
            "first_name": "Iris",
            "last_name": "Lang",
            "birth_date": "1961-06-15",
            "status": "regular",
        }
        assert compute_fee_class(member, "2026-06-14") == "adult"
        assert compute_fee_class(member, "2026-06-15") == "pensioner"

    def test_exactly_18_birthday(self):
        """R-20: exactly 18 on birthday -> adult."""
        member = {
            "member_id": "M0010",
            "first_name": "Jan",
            "last_name": "Mueller",
            "birth_date": "2008-03-10",
            "status": "regular",
        }
        assert compute_fee_class(member, "2026-03-09") == "youth"
        assert compute_fee_class(member, "2026-03-10") == "adult"

    def test_honorary_youth(self):
        """R-20: honorary status always wins, even if youth."""
        member = {
            "member_id": "M0011",
            "first_name": "Karl",
            "last_name": "Neumann",
            "birth_date": "2010-06-15",
            "status": "honorary",
        }
        assert compute_fee_class(member, "2026-06-15") == "honorary"
