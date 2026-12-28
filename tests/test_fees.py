"""Tests for R-20, R-21, R-22, R-23: Fee computation."""
import sys
sys.path.insert(0, '..')
from run import get_fee_class, owes_half, get_first_day_in_half, apply_family_cap, round2
from datetime import date

def test_fee_class_adult():
    m = {"member_id": "M001", "birth_date": "1990-01-01", "status": "regular"}
    assert get_fee_class(m, date(2026, 6, 1), [], {"M001": "regular"}) == "adult"

def test_fee_class_youth():
    m = {"member_id": "M001", "birth_date": "2015-06-15", "status": "regular"}
    assert get_fee_class(m, date(2026, 6, 1), [], {"M001": "regular"}) == "youth"

def test_fee_class_pensioner_by_age():
    m = {"member_id": "M001", "birth_date": "1958-01-01", "status": "regular"}
    assert get_fee_class(m, date(2026, 6, 1), [], {"M001": "regular"}) == "pensioner"

def test_fee_class_pensioner_by_status():
    status_changes = []
    m = {"member_id": "M001", "birth_date": "1990-01-01", "status": "pensioner"}
    assert get_fee_class(m, date(2026, 6, 1), status_changes, {"M001": "pensioner"}) == "pensioner"

def test_fee_class_student():
    status_changes = []
    m = {"member_id": "M001", "birth_date": "1990-01-01", "status": "student"}
    assert get_fee_class(m, date(2026, 6, 1), status_changes, {"M001": "student"}) == "student"

def test_fee_class_honorary():
    status_changes = []
    m = {"member_id": "M001", "birth_date": "1990-01-01", "status": "honorary"}
    assert get_fee_class(m, date(2026, 6, 1), status_changes, {"M001": "honorary"}) == "honorary"

def test_fee_class_status_change():
    status_changes = [{"member_id": "M001", "date": "2026-07-01", "old_status": "regular", "new_status": "student"}]
    m = {"member_id": "M001", "birth_date": "1990-01-01", "status": "regular"}
    # Before change: regular -> adult (age 36)
    assert get_fee_class(m, date(2026, 6, 1), status_changes, {"M001": "regular"}) == "adult"
    # After change: student
    assert get_fee_class(m, date(2026, 7, 1), status_changes, {"M001": "regular"}) == "student"

def test_owes_half_on_h1():
    m = {"member_id": "M001", "joined": "2026-01-15", "left": ""}
    assert owes_half(m, date(2026, 1, 1), date(2026, 6, 30)) == True

def test_owes_half_on_h2():
    m = {"member_id": "M001", "joined": "2026-07-15", "left": ""}
    assert owes_half(m, date(2026, 7, 1), date(2026, 12, 31)) == True

def test_owes_half_not_joined_yet():
    m = {"member_id": "M001", "joined": "2026-07-01", "left": ""}
    assert owes_half(m, date(2026, 1, 1), date(2026, 6, 30)) == False

def test_owes_half_left_before_half():
    m = {"member_id": "M001", "joined": "2026-01-01", "left": "2026-01-15"}
    assert owes_half(m, date(2026, 7, 1), date(2026, 12, 31)) == False

def test_first_day_in_half():
    m = {"member_id": "M001", "joined": "2026-03-15", "left": ""}
    assert get_first_day_in_half(m, date(2026, 1, 1), date(2026, 6, 30)) == date(2026, 3, 15)

def test_first_day_h2():
    m = {"member_id": "M001", "joined": "2026-08-01", "left": ""}
    assert get_first_day_in_half(m, date(2026, 7, 1), date(2026, 12, 31)) == date(2026, 8, 1)

def test_family_cap():
    records = [
        {"member_id": "M001", "family_id": "F001", "fee": 60.0, "family_reduction": 0.0, "birth_date": "1990-01-01"},
        {"member_id": "M002", "family_id": "F001", "fee": 60.0, "family_reduction": 0.0, "birth_date": "1990-06-01"},
        {"member_id": "M003", "family_id": "F001", "fee": 60.0, "family_reduction": 0.0, "birth_date": "1990-11-01"},
    ]
    config = {"family_cap": 150}
    apply_family_cap(records, config)
    # Total = 180, cap = 150, reduction = 30
    total_reduction = sum(r["family_reduction"] for r in records)
    assert round2(total_reduction) == 30.0

def test_family_cap_no_reduction_needed():
    records = [
        {"member_id": "M001", "family_id": "F001", "fee": 60.0, "family_reduction": 0.0, "birth_date": "1990-01-01"},
        {"member_id": "M002", "family_id": "F001", "fee": 60.0, "family_reduction": 0.0, "birth_date": "1990-06-01"},
    ]
    config = {"family_cap": 300}
    apply_family_cap(records, config)
    total_reduction = sum(r["family_reduction"] for r in records)
    assert round2(total_reduction) == 0.0

if __name__ == "__main__":
    test_fee_class_adult()
    test_fee_class_youth()
    test_fee_class_pensioner_by_age()
    test_fee_class_pensioner_by_status()
    test_fee_class_student()
    test_fee_class_honorary()
    test_fee_class_status_change()
    test_owes_half_on_h1()
    test_owes_half_on_h2()
    test_owes_half_not_joined_yet()
    test_owes_half_left_before_half()
    test_first_day_in_half()
    test_first_day_h2()
    test_family_cap()
    test_family_cap_no_reduction_needed()
    print("All fee tests passed!")
