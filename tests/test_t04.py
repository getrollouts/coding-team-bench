"""Tests for ticket T04: Fee computation (F-10)."""
import os
import sys

repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from clubadmin.fees import (
    compute_fee_class,
    compute_half_fee,
    apply_discount,
    apply_family_cap,
    compute_fees,
    write_fees,
)
from clubadmin.data_types import Member, Config, FeeRecord, MemberChange


def create_config(year=2026, today="2026-11-17", family_cap=260.0):
    """Create a test config."""
    return Config(
        year=year,
        today=today,
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=family_cap,
        due_date="2026-03-31",
        collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5,
        reminder_fees={"1": 0, "2": 10, "3": 20},
    )


def create_member(
    member_id="M0001",
    first_name="John",
    last_name="Doe",
    birth_date="1990-01-01",
    street="Main St 1",
    zip="4000",
    city="Basel",
    email="john@example.ch",
    iban="CH123",
    family_id="F001",
    status="regular",
    joined="2020-01-01",
    left="",
):
    """Create a test member."""
    return Member(
        member_id=member_id,
        first_name=first_name,
        last_name=last_name,
        birth_date=birth_date,
        street=street,
        zip=zip,
        city=city,
        email=email,
        iban=iban,
        family_id=family_id,
        status=status,
        joined=joined,
        left=left,
    )


def test_compute_fee_class():
    """Tests for compute_fee_class (R-20)."""
    # Honorary
    assert compute_fee_class("1990-01-01", "honorary", "2026-06-15") == "honorary"
    # Youth under 18
    assert compute_fee_class("2010-06-15", "regular", "2026-01-01") == "youth"
    # Age on birthday
    assert compute_fee_class("2008-03-10", "regular", "2026-03-09") == "youth"
    assert compute_fee_class("2008-03-10", "regular", "2026-03-10") == "adult"
    # Student
    assert compute_fee_class("1990-01-01", "student", "2026-06-15") == "student"
    # Pensioner status
    assert compute_fee_class("1990-01-01", "pensioner", "2026-06-15") == "pensioner"
    # Age >= 65
    assert compute_fee_class("1960-01-01", "regular", "2026-01-01") == "pensioner"
    # Adult
    assert compute_fee_class("1990-01-01", "regular", "2026-06-15") == "adult"


def test_compute_half_fee():
    """Tests for compute_half_fee (R-21)."""
    # Full year member
    m = create_member(joined="2020-01-01", left="")
    config = create_config()
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", [], {})
    class_h2, fee_h2 = compute_half_fee(m, config, "H2", [], {})
    assert class_h1 == "adult" and fee_h1 == 60.00
    assert class_h2 == "adult" and fee_h2 == 60.00

    # Joined mid-year
    m = create_member(joined="2026-07-15", left="")
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", [], {})
    class_h2, fee_h2 = compute_half_fee(m, config, "H2", [], {})
    assert class_h1 == "" and fee_h1 == 0.0
    assert class_h2 == "adult" and fee_h2 == 60.00

    # Left mid-year
    m = create_member(joined="2020-01-01", left="2026-06-15")
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", [], {})
    class_h2, fee_h2 = compute_half_fee(m, config, "H2", [], {})
    assert class_h1 == "adult" and fee_h1 == 60.00
    assert class_h2 == "" and fee_h2 == 0.0

    # Left before year
    m = create_member(joined="2020-01-01", left="2025-12-31")
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", [], {})
    class_h2, fee_h2 = compute_half_fee(m, config, "H2", [], {})
    assert class_h1 == "" and fee_h1 == 0.0
    assert class_h2 == "" and fee_h2 == 0.0

    # Youth
    m = create_member(birth_date="2010-06-15", status="regular", joined="2020-01-01", left="")
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", [], {})
    assert class_h1 == "youth" and fee_h1 == 30.00

    # Student
    m = create_member(status="student", joined="2020-01-01", left="")
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", [], {})
    assert class_h1 == "student" and fee_h1 == 40.00

    # Pensioner
    m = create_member(status="pensioner", joined="2020-01-01", left="")
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", [], {})
    assert class_h1 == "pensioner" and fee_h1 == 40.00

    # Honorary
    m = create_member(status="honorary", joined="2020-01-01", left="")
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", [], {})
    assert class_h1 == "honorary" and fee_h1 == 0.0


def test_apply_discount():
    """Tests for apply_discount (R-22)."""
    # No discount
    result = apply_discount(120.0, [], "M0001", 2026)
    assert result == 120.00
    # 10% discount
    discounts = [{"member_id": "M0001", "year": "2026", "percent": "10"}]
    result = apply_discount(120.0, discounts, "M0001", 2026)
    assert result == 108.00
    # Wrong member
    result = apply_discount(120.0, discounts, "M0002", 2026)
    assert result == 120.00


def test_apply_family_cap():
    """Tests for apply_family_cap (R-23)."""
    # No cap exceeded
    m1 = create_member(member_id="M0001", family_id="F001", birth_date="1990-01-01")
    m2 = create_member(member_id="M0002", family_id="F001", birth_date="1995-01-01")
    records = [
        FeeRecord("M0001", 2026, "adult", "adult", 60.00, 60.00, 0.0, 0.0, 0.0),
        FeeRecord("M0002", 2026, "adult", "adult", 60.00, 60.00, 0.0, 0.0, 0.0),
    ]
    config = create_config(family_cap=260.0)
    result = apply_family_cap(records, config, [m1, m2])
    assert result[0].family_reduction == 0.0
    assert result[1].family_reduction == 0.0

    # Cap exceeded
    m1 = create_member(member_id="M0001", family_id="F001", birth_date="1990-01-01")
    m2 = create_member(member_id="M0002", family_id="F001", birth_date="2000-01-01")
    records = [
        FeeRecord("M0001", 2026, "adult", "adult", 60.00, 60.00, 0.0, 0.0, 0.0),
        FeeRecord("M0002", 2026, "adult", "adult", 60.00, 60.00, 0.0, 0.0, 0.0),
    ]
    config = create_config(family_cap=100.0)
    result = apply_family_cap(records, config, [m1, m2])
    assert result[1].family_reduction == 120.0  # M0002 (youngest)
    assert result[0].family_reduction == 20.0  # M0001

    # Honorary counts as zero
    m1 = create_member(member_id="M0001", family_id="F001", birth_date="1990-01-01", status="honorary")
    m2 = create_member(member_id="M0002", family_id="F001", birth_date="1995-01-01")
    records = [
        FeeRecord("M0001", 2026, "honorary", "honorary", 0.0, 0.0, 0.0, 0.0, 0.0),
        FeeRecord("M0002", 2026, "adult", "adult", 60.00, 60.00, 0.0, 0.0, 0.0),
    ]
    config = create_config(family_cap=260.0)
    result = apply_family_cap(records, config, [m1, m2])
    assert result[0].family_reduction == 0.0
    assert result[1].family_reduction == 0.0


def test_compute_fees():
    """Tests for compute_fees."""
    m1 = create_member(member_id="M0001", status="regular", joined="2020-01-01", left="")
    config = create_config()
    records = compute_fees([m1], config, [])
    assert len(records) == 1
    assert records[0].member_id == "M0001"
    assert records[0].class_h1 == "adult"
    assert records[0].class_h2 == "adult"
    assert records[0].fee_h1 == 60.00
    assert records[0].fee_h2 == 60.00
    assert records[0].discount == 0.0
    assert records[0].family_reduction == 0.0
    assert records[0].fee == 120.00

    # With discount
    m1 = create_member(member_id="M0001", status="regular", joined="2020-01-01", left="")
    discounts = [{"member_id": "M0001", "year": "2026", "percent": "10"}]
    records = compute_fees([m1], config, discounts)
    assert records[0].discount == 12.00
    assert records[0].fee == 108.00


def test_status_changes():
    """Tests for status changes in compute_half_fee."""
    m = create_member(member_id="M0001", status="regular", joined="2020-01-01", left="")
    config = create_config()
    changes = [MemberChange("C1", "2026-08-17", "M0001", "status", "pensioner")]
    original_statuses = {"M0001": "regular"}
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", changes, original_statuses)
    class_h2, fee_h2 = compute_half_fee(m, config, "H2", changes, original_statuses)
    # H1: status = regular, age 36 -> adult
    assert class_h1 == "adult" and fee_h1 == 60.00
    # H2: first day 2026-07-01, status = regular (change on 08-17) -> adult
    assert class_h2 == "adult" and fee_h2 == 60.00

    # Status change before H2
    changes = [MemberChange("C1", "2026-06-15", "M0001", "status", "pensioner")]
    original_statuses = {"M0001": "regular"}
    class_h1, fee_h1 = compute_half_fee(m, config, "H1", changes, original_statuses)
    class_h2, fee_h2 = compute_half_fee(m, config, "H2", changes, original_statuses)
    assert class_h1 == "adult" and fee_h1 == 60.00
    # H2: status = pensioner (change on 06-15) -> pensioner
    assert class_h2 == "pensioner" and fee_h2 == 40.00


def run_test():
    """Run all T04 tests."""
    test_compute_fee_class()
    test_compute_half_fee()
    test_apply_discount()
    test_apply_family_cap()
    test_compute_fees()
    test_status_changes()
    print("All T04 tests passed.")


if __name__ == "__main__":
    run_test()
