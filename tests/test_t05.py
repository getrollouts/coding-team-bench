"""Tests for ticket T05: Fee class computation (R-20) and half-year fee calculation (R-21).

These tests are derived solely from CLIENT_SPEC.md rules R-20 and R-21.
They call the functions through the interfaces defined in DESIGN.md.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_types import Member, Config, FeeRecord
from src import fees


# ──────────────────────────────────────────────────────────────────────
# Fixtures – small hand-made inputs derived from CLIENT_SPEC.md
# ──────────────────────────────────────────────────────────────────────

def _make_config():
    """Return a minimal Config matching examples/config.json."""
    return Config(
        year=2026,
        today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260,
        due_date="2026-03-31",
        collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH9300762011623852957", "creditor_id": "CH12ZZZ00000012345"},
        return_fee=5,
        reminder_fees={"1": 0, "2": 10, "3": 20},
    )


def _member(member_id, birth_date, status, joined, left=""):
    """Helper to create a minimal Member."""
    return Member(
        member_id=member_id,
        first_name="Test",
        last_name="User",
        birth_date=birth_date,
        street="Street 1",
        zip="1000",
        city="City1",
        email="test@example.ch",
        iban="",
        family_id="",
        status=status,
        joined=joined,
        left=left,
    )


# ──────────────────────────────────────────────────────────────────────
# R-20: Fee class computation
# ──────────────────────────────────────────────────────────────────────

def test_r20_honorary():
    """R-20: Honorary member gets class 'honorary' regardless of age or date."""
    m = _member("M0001", "1950-01-01", "honorary", "2020-01-01", "")
    cls = fees.compute_fee_class(m, "2026-06-15")
    assert cls == "honorary"
    cls2 = fees.compute_fee_class(m, "2026-07-01")
    assert cls2 == "honorary"


def test_r20_youth_before_18():
    """R-20: A member younger than 18 on the given day is 'youth'."""
    # Born 2008-06-15, on 2026-01-01 they are 17 years old -> youth
    m = _member("M0001", "2008-06-15", "regular", "2020-01-01", "")
    cls = fees.compute_fee_class(m, "2026-01-01")
    assert cls == "youth"


def test_r20_becomes_adult_on_birthday():
    """R-20: Age changes on birthday. Born 2008-06-15, on 2026-06-15 they turn 18 -> adult (not youth)."""
    m = _member("M0001", "2008-06-15", "regular", "2020-01-01", "")
    # Day before birthday: still 17 -> youth
    cls_before = fees.compute_fee_class(m, "2026-06-14")
    assert cls_before == "youth"
    # On birthday: turns 18 -> adult (since regular status, not student, not pensioner)
    cls_on = fees.compute_fee_class(m, "2026-06-15")
    assert cls_on == "adult"


def test_r20_student():
    """R-20: Member with status='student' and age >= 18 is 'student'."""
    m = _member("M0001", "1990-01-01", "student", "2020-01-01", "")
    cls = fees.compute_fee_class(m, "2026-06-15")
    assert cls == "student"


def test_r20_pensioner_by_status():
    """R-20: Member with status='pensioner' and age < 65 is 'pensioner'."""
    m = _member("M0001", "1990-01-01", "pensioner", "2020-01-01", "")
    cls = fees.compute_fee_class(m, "2026-06-15")
    assert cls == "pensioner"


def test_r20_pensioner_by_age():
    """R-20: Member with status='regular' but age >= 65 is 'pensioner'."""
    # Born 1961-07-01, on 2026-07-01 they turn 65
    m = _member("M0001", "1961-07-01", "regular", "2020-01-01", "")
    cls_before = fees.compute_fee_class(m, "2026-06-30")
    assert cls_before == "adult"  # age 64
    cls_on = fees.compute_fee_class(m, "2026-07-01")
    assert cls_on == "pensioner"  # age 65


def test_r20_adult():
    """R-20: Regular member, age >= 18, not student, not pensioner, not honorary -> adult."""
    m = _member("M0001", "1980-01-01", "regular", "2020-01-01", "")
    cls = fees.compute_fee_class(m, "2026-06-15")
    assert cls == "adult"


def test_r20_honorary_overrides_youth():
    """R-20: Honorary status overrides youth. A 10-year-old honorary member is 'honorary'."""
    m = _member("M0001", "2016-01-01", "honorary", "2020-01-01", "")
    cls = fees.compute_fee_class(m, "2026-06-15")
    assert cls == "honorary"


def test_r20_student_overrides_pensioner_by_age():
    """R-20: student status takes priority over pensioner (age >= 65)."""
    m = _member("M0001", "1950-01-01", "student", "2020-01-01", "")
    cls = fees.compute_fee_class(m, "2026-06-15")
    assert cls == "student"


# ──────────────────────────────────────────────────────────────────────
# R-21: Half-year fee calculation
# ──────────────────────────────────────────────────────────────────────















def test_r21_left_before_h1():
    """R-21: Member left 2025-12-31. Not a member in 2026 at all.
    H1: empty. H2: empty.
    """
    m = _member("M0001", "1980-01-01", "regular", "2020-01-01", "2025-12-31")
    config = _make_config()

    cls_h1, fee_h1 = fees.compute_half_fee(m, config, "H1")
    assert cls_h1 == ""
    assert fee_h1 == 0.00

    cls_h2, fee_h2 = fees.compute_half_fee(m, config, "H2")
    assert cls_h2 == ""
    assert fee_h2 == 0.00


def test_r21_no_membership():
    """R-21: Member joins 2027-01-01 (after 2026). Not a member in 2026.
    H1: empty. H2: empty.
    """
    m = _member("M0001", "1980-01-01", "regular", "2027-01-01", "")
    config = _make_config()

    cls_h1, fee_h1 = fees.compute_half_fee(m, config, "H1")
    assert cls_h1 == ""
    assert fee_h1 == 0.00

    cls_h2, fee_h2 = fees.compute_half_fee(m, config, "H2")
    assert cls_h2 == ""
    assert fee_h2 == 0.00


def test_r21_joined_left_same_day_in_h1():
    """R-21: Member joins and leaves on 2026-03-15.
    H1: member is a member on 2026-03-15. First day of H1 on which member is a member = 2026-03-15.
    Class on 2026-03-15 = adult.
    H2: member is NOT a member on any day of H2. H2 = empty.
    """
    m = _member("M0001", "1980-01-01", "regular", "2026-03-15", "2026-03-15")
    config = _make_config()

    cls_h1, fee_h1 = fees.compute_half_fee(m, config, "H1")
    assert cls_h1 == "adult"
    assert fee_h1 == 60.00

    cls_h2, fee_h2 = fees.compute_half_fee(m, config, "H2")
    assert cls_h2 == ""
    assert fee_h2 == 0.00


def test_r21_joined_left_same_day_in_h2():
    """R-21: Member joins and leaves on 2026-09-01.
    H1: Not a member. H1 = empty.
    H2: member is a member on 2026-09-01. First day of H2 on which member is a member = 2026-09-01.
    Class on 2026-09-01 = adult.
    """
    m = _member("M0001", "1980-01-01", "regular", "2026-09-01", "2026-09-01")
    config = _make_config()

    cls_h1, fee_h1 = fees.compute_half_fee(m, config, "H1")
    assert cls_h1 == ""
    assert fee_h1 == 0.00

    cls_h2, fee_h2 = fees.compute_half_fee(m, config, "H2")
    assert cls_h2 == "adult"
    assert fee_h2 == 60.00


def test_r21_member_left_exactly_on_h1_last_day():
    """R-21: Member left 2026-06-30 (last day of H1).
    H1: member is a member on 2026-06-30. First day of H1 on which member is a member = 2026-01-01.
    Class on 2026-01-01 = adult.
    H2: member is NOT a member on any day of H2 (left 2026-06-30). H2 = empty.
    """
    m = _member("M0001", "1980-01-01", "regular", "2020-01-01", "2026-06-30")
    config = _make_config()

    cls_h1, fee_h1 = fees.compute_half_fee(m, config, "H1")
    assert cls_h1 == "adult"
    assert fee_h1 == 60.00

    cls_h2, fee_h2 = fees.compute_half_fee(m, config, "H2")
    assert cls_h2 == ""
    assert fee_h2 == 0.00


def test_r21_member_joins_exactly_on_h2_first_day():
    """R-21: Member joins 2026-07-01 (first day of H2).
    H1: Not a member. H1 = empty.
    H2: member is a member on 2026-07-01. First day of H2 on which member is a member = 2026-07-01.
    Class on 2026-07-01 = adult.
    """
    m = _member("M0001", "1980-01-01", "regular", "2026-07-01", "")
    config = _make_config()

    cls_h1, fee_h1 = fees.compute_half_fee(m, config, "H1")
    assert cls_h1 == ""
    assert fee_h1 == 0.00

    cls_h2, fee_h2 = fees.compute_half_fee(m, config, "H2")
    assert cls_h2 == "adult"
    assert fee_h2 == 60.00


def test_r21_class_on_first_day_of_half():
    """R-21: Member joins 2026-04-01, never leaves.
    H1: member is a member on 2026-04-01. First day of H1 on which member is a member = 2026-04-01.
    Class on 2026-04-01 = adult.
    H2: member is a member on 2026-07-01. First day of H2 on which member is a member = 2026-07-01.
    Class on 2026-07-01 = adult.
    Member OWES both halves (left='' means still a member).
    """
    m = _member("M0001", "1980-01-01", "regular", "2026-04-01", "")
    config = _make_config()

    cls_h1, fee_h1 = fees.compute_half_fee(m, config, "H1")
    assert cls_h1 == "adult"
    assert fee_h1 == 60.00

    cls_h2, fee_h2 = fees.compute_half_fee(m, config, "H2")
    assert cls_h2 == "adult"
    assert fee_h2 == 60.00










def test_r20_youth_exact_18():
    """R-20: A member who is exactly 18 on the given day is NOT youth (youth is <18).
    Born 2008-03-10, on 2026-03-10 they turn 18 -> adult (regular status).
    """
    m = _member("M0001", "2008-03-10", "regular", "2020-01-01", "")
    cls = fees.compute_fee_class(m, "2026-03-10")
    assert cls == "adult"


def test_r20_youth_just_before_18():
    """R-20: A member who is 17 years and 364 days old is still youth."""
    m = _member("M0001", "2008-03-10", "regular", "2020-01-01", "")
    cls = fees.compute_fee_class(m, "2026-03-09")
    assert cls == "youth"


def test_r20_pensioner_exact_65():
    """R-20: A member who is exactly 65 on the given day is pensioner."""
    m = _member("M0001", "1961-01-01", "regular", "2020-01-01", "")
    cls_on = fees.compute_fee_class(m, "2026-01-01")
    assert cls_on == "pensioner"


def test_r20_pensioner_just_before_65():
    """R-20: A member who is 64 years and 364 days old is still adult (if regular status)."""
    m = _member("M0001", "1961-01-01", "regular", "2020-01-01", "")
    cls_before = fees.compute_fee_class(m, "2025-12-31")
    assert cls_before == "adult"








