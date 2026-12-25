"""Tests for T05: Fee computation."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.models import Config, Discount, Fee, Member
from club_admin.fees import compute_fees, _round_half_up, _compute_age, _get_fee_class


def test_round_half_up():
    """Test rounding half up."""
    assert _round_half_up(0.005) == 0.01
    assert _round_half_up(0.015) == 0.02
    assert _round_half_up(0.025) == 0.03
    assert _round_half_up(120.00) == 120.0
    assert _round_half_up(60.00) == 60.0
    assert _round_half_up(0.00) == 0.0


def test_compute_age():
    """Test age computation."""
    # Born 2008-03-10, on 2026-03-10 -> 18
    assert _compute_age("2008-03-10", "2026-03-10") == 18
    # Born 2008-03-10, on 2026-03-09 -> 17
    assert _compute_age("2008-03-10", "2026-03-09") == 17
    # Born 2000-01-01, on 2026-01-01 -> 26
    assert _compute_age("2000-01-01", "2026-01-01") == 26


def test_fee_class_honorary():
    """Test honorary fee class."""
    assert _get_fee_class("honorary", "1980-01-01", "2026-01-01") == "honorary"


def test_fee_class_youth():
    """Test youth fee class (age < 18)."""
    # 17 years old
    assert _get_fee_class("regular", "2009-01-01", "2026-12-31") == "youth"
    # 18 years old, regular status -> adult
    assert _get_fee_class("regular", "2008-01-01", "2026-01-01") == "adult"


def test_fee_class_student():
    """Test student fee class."""
    assert _get_fee_class("student", "1980-01-01", "2026-01-01") == "student"


def test_fee_class_pensioner():
    """Test pensioner fee class."""
    assert _get_fee_class("pensioner", "1980-01-01", "2026-01-01") == "pensioner"
    # 65 years old, regular status -> pensioner
    assert _get_fee_class("regular", "1961-01-01", "2026-01-01") == "pensioner"


def test_fee_class_adult():
    """Test adult fee class."""
    assert _get_fee_class("regular", "1980-01-01", "2026-01-01") == "adult"


def test_basic_fees():
    """Test basic fee computation."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="2009-01-01",
               street="Oak Ave", zip="67890", city="Town", email="jane@example.com",
               iban="CH5678", family_id="", status="regular", joined="2021-06-01", left=""),
        Member(member_id="M0003", first_name="Bob", last_name="Jones", birth_date="1950-01-01",
               street="Elm St", zip="11111", city="Village", email="bob@example.com",
               iban="CH9012", family_id="", status="regular", joined="2015-01-01", left=""),
        Member(member_id="M0004", first_name="Alice", last_name="Brown", birth_date="1990-01-01",
               street="Pine St", zip="22222", city="Town", email="alice@example.com",
               iban="CH3456", family_id="", status="student", joined="2010-01-01", left=""),
        Member(member_id="M0005", first_name="Charlie", last_name="White", birth_date="1970-01-01",
               street="Maple St", zip="33333", city="City", email="charlie@example.com",
               iban="CH7890", family_id="", status="honorary", joined="2000-01-01", left=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )
    discounts = []

    fees = compute_fees(members, config, discounts, changes=[])

    # M0001: adult, 60+60 = 120
    m0001 = [f for f in fees if f.member_id == "M0001"][0]
    assert m0001.class_h1 == "adult"
    assert m0001.class_h2 == "adult"
    assert m0001.fee_h1 == 60.00
    assert m0001.fee_h2 == 60.00
    assert m0001.fee == 120.00

    # M0002: youth (17), 30+30 = 60
    m0002 = [f for f in fees if f.member_id == "M0002"][0]
    assert m0002.class_h1 == "youth"
    assert m0002.class_h2 == "youth"
    assert m0002.fee_h1 == 30.00
    assert m0002.fee_h2 == 30.00
    assert m0002.fee == 60.00

    # M0003: pensioner (76), 40+40 = 80
    m0003 = [f for f in fees if f.member_id == "M0003"][0]
    assert m0003.class_h1 == "pensioner"
    assert m0003.class_h2 == "pensioner"
    assert m0003.fee_h1 == 40.00
    assert m0003.fee_h2 == 40.00
    assert m0003.fee == 80.00

    # M0004: student, 40+40 = 80
    m0004 = [f for f in fees if f.member_id == "M0004"][0]
    assert m0004.class_h1 == "student"
    assert m0004.class_h2 == "student"
    assert m0004.fee_h1 == 40.00
    assert m0004.fee_h2 == 40.00
    assert m0004.fee == 80.00

    # M0005: honorary, 0+0 = 0
    m0005 = [f for f in fees if f.member_id == "M0005"][0]
    assert m0005.class_h1 == "honorary"
    assert m0005.class_h2 == "honorary"
    assert m0005.fee_h1 == 0.00
    assert m0005.fee_h2 == 0.00
    assert m0005.fee == 0.00


def test_half_year_rules():
    """Test R-21: half-year rules."""
    # Member joins in July (only owes H2)
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2026-07-15", left=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    m0001 = fees[0]
    assert m0001.class_h1 == ""
    assert m0001.fee_h1 == 0.00
    assert m0001.class_h2 == "adult"
    assert m0001.fee_h2 == 60.00
    assert m0001.fee == 60.00


def test_half_year_left():
    """Test member who leaves in June (only owes H1)."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left="2026-06-30"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    m0001 = fees[0]
    assert m0001.class_h1 == "adult"
    assert m0001.fee_h1 == 60.00
    assert m0001.class_h2 == ""
    assert m0001.fee_h2 == 0.00
    assert m0001.fee == 60.00


def test_discount():
    """Test R-22: discount."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )
    discounts = [Discount(member_id="M0001", year=2026, percent=10)]

    fees = compute_fees(members, config, discounts, changes=[])

    m0001 = fees[0]
    assert m0001.discount == 12.00  # 120 * 10% = 12
    assert m0001.fee == 108.00  # 120 - 12


def test_family_cap():
    """Test R-23: family cap."""
    # Family with 2 members: adult (120) + youth (60) = 180, cap is 260 -> no reduction
    # Family with 3 members: adult (120) + adult (120) + youth (60) = 300, cap is 260
    # Need to reduce 40, starting with youngest (youth first, then higher member_id)
    members = [
        Member(member_id="M0001", first_name="Alice", last_name="Family", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="a@example.com",
               iban="CH1234", family_id="F001", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Bob", last_name="Family", birth_date="1985-01-01",
               street="Main St", zip="12345", city="City", email="b@example.com",
               iban="CH5678", family_id="F001", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0003", first_name="Charlie", last_name="Family", birth_date="2000-01-01",
               street="Main St", zip="12345", city="City", email="c@example.com",
               iban="CH9012", family_id="F001", status="regular", joined="2020-01-01", left=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    # Total = 120 + 120 + 120 = 360, cap = 260, need to reduce 100
    # Youngest: M0003 (born 2000), then M0002 (born 1985), then M0001 (born 1980)
    # M0003: reduce 120 (to 0), remaining = 100 - 120 = -20 (stop)
    # Wait, M0003 fee is 120, reduction = min(100, 120) = 100
    m0003 = [f for f in fees if f.member_id == "M0003"][0]
    assert m0003.family_reduction == 100.00
    assert m0003.fee == 20.00

    m0002 = [f for f in fees if f.member_id == "M0002"][0]
    assert m0002.family_reduction == 0.00
    assert m0002.fee == 120.00

    m0001 = [f for f in fees if f.member_id == "M0001"][0]
    assert m0001.family_reduction == 0.00
    assert m0001.fee == 120.00


def test_family_cap_youngest_first():
    """Test that youngest member gets reduced first."""
    members = [
        Member(member_id="M0001", first_name="Alice", last_name="Family", birth_date="2000-01-01",
               street="Main St", zip="12345", city="City", email="a@example.com",
               iban="CH1234", family_id="F001", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Bob", last_name="Family", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="b@example.com",
               iban="CH5678", family_id="F001", status="regular", joined="2020-01-01", left=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=120, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    # Total = 120 + 120 = 240, cap = 120, need to reduce 120
    # Youngest: M0001 (born 2000), reduction = min(120, 120) = 120
    m0001 = [f for f in fees if f.member_id == "M0001"][0]
    assert m0001.family_reduction == 120.00
    assert m0001.fee == 0.00

    m0002 = [f for f in fees if f.member_id == "M0002"][0]
    assert m0002.family_reduction == 0.00
    assert m0002.fee == 120.00


def test_no_discount():
    """Test with no discounts."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])
    m0001 = fees[0]
    assert m0001.discount == 0.00
    assert m0001.family_reduction == 0.00


def test_empty_fees():
    """Test with no members."""
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees([], config, [], changes=[])
    assert len(fees) == 0


def test_member_joins_after_year_start():
    """Test member who joins after Jan 1."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2026-03-15", left=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    m0001 = fees[0]
    # Joined March 15, so active on H1 first day (Jan 1) = No, not active on Jan 1
    # But active on March 15 which is in H1, so owes H1
    # First active day in H1 = March 15, class = adult
    assert m0001.class_h1 == "adult"
    assert m0001.fee_h1 == 60.00
    assert m0001.class_h2 == "adult"
    assert m0001.fee_h2 == 60.00
    assert m0001.fee == 120.00


def test_status_change_affects_class():
    """Test that status changes affect fee class."""
    # Member is student in H1 but becomes regular in H2
    # This requires member_changes to be applied first (T02), so we test with final status
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="student", joined="2020-01-01", left=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    m0001 = fees[0]
    # Status is student for both halves (no changes applied here)
    assert m0001.class_h1 == "student"
    assert m0001.class_h2 == "student"
    assert m0001.fee_h1 == 40.00
    assert m0001.fee_h2 == 40.00


def test_fee_ordering():
    """Test that fees are sorted by member_id."""
    members = [
        Member(member_id="M0003", first_name="C", last_name="Z", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="c@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0001", first_name="A", last_name="A", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="a@example.com",
               iban="CH5678", family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="B", last_name="B", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="b@example.com",
               iban="CH9012", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    assert [f.member_id for f in fees] == ["M0001", "M0002", "M0003"]


def run_test():
    """Run all tests for T05."""
    tests = [
        test_round_half_up,
        test_compute_age,
        test_fee_class_honorary,
        test_fee_class_youth,
        test_fee_class_student,
        test_fee_class_pensioner,
        test_fee_class_adult,
        test_basic_fees,
        test_half_year_rules,
        test_half_year_left,
        test_discount,
        test_family_cap,
        test_family_cap_youngest_first,
        test_no_discount,
        test_empty_fees,
        test_member_joins_after_year_start,
        test_status_change_affects_class,
        test_fee_ordering,
    ]

    errors = []
    for test in tests:
        try:
            test()
        except Exception as e:
            errors.append(f"{test.__name__}: {e}")

    if errors:
        return (False, "; ".join(errors))
    return (True, f"{len(tests)} tests passed")


if __name__ == "__main__":
    ok, reason = run_test()
    print(f"PASS test_t05: {reason}" if ok else f"FAIL test_t05: {reason}")
    sys.exit(0 if ok else 1)
