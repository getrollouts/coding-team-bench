"""Tests for ticket T06: Fee computation (R-20, R-21, R-22, R-23) and fees.csv (F-10).

Every test is a module-level function test_* without arguments.
Tests are derived from CLIENT_SPEC.md rules only, not from the current code.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.fees import compute_fees
from tests.fixtures.config import CONFIG
from tests.fixtures.members import MEMBERS
from tests.fixtures.discounts import DISCOUNTS


def _make_member(member_id="M0001", first_name="Test", last_name="Member",
               birth_date="1990-01-01", family_id="", status="regular",
               joined="2020-01-01", left=""):
    return {
        "member_id": member_id,
        "first_name": first_name,
        "last_name": last_name,
        "birth_date": birth_date,
        "street": "Hauptstrasse 1",
        "zip": "8000",
        "city": "Zurich",
        "email": member_id.lower() + "@example.ch",
        "iban": "",
        "family_id": family_id,
        "status": status,
        "joined": joined,
        "left": left,
    }


def test_r20_honorary_member():
    members = [_make_member(status="honorary", birth_date="1950-01-01")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "honorary"
    assert fees[0]["class_h2"] == "honorary"
    assert fees[0]["fee_h1"] == "0.00"
    assert fees[0]["fee_h2"] == "0.00"
    assert fees[0]["fee"] == "0.00"


def test_r20_youth_under_18():
    members = [_make_member(birth_date="2010-03-10")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "youth"
    assert fees[0]["class_h2"] == "youth"
    assert fees[0]["fee_h1"] == "30.00"
    assert fees[0]["fee_h2"] == "30.00"


def test_r20_student_status():
    members = [_make_member(status="student")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "student"
    assert fees[0]["class_h2"] == "student"
    assert fees[0]["fee_h1"] == "40.00"
    assert fees[0]["fee_h2"] == "40.00"


def test_r20_pensioner_status():
    members = [_make_member(status="pensioner")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "pensioner"
    assert fees[0]["class_h2"] == "pensioner"
    assert fees[0]["fee_h1"] == "40.00"
    assert fees[0]["fee_h2"] == "40.00"


def test_r20_adult_default():
    members = [_make_member(status="regular", birth_date="1990-05-15")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "adult"
    assert fees[0]["class_h2"] == "adult"
    assert fees[0]["fee_h1"] == "60.00"
    assert fees[0]["fee_h2"] == "60.00"


def test_r20_pensioner_by_age_65():
    members = [_make_member(status="regular", birth_date="1960-01-01")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "pensioner"
    assert fees[0]["class_h2"] == "pensioner"




def test_r20_becoming_65_on_birthday():
    members = [_make_member(status="regular", birth_date="1961-07-01")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "adult"
    assert fees[0]["class_h2"] == "pensioner"
    assert fees[0]["fee_h1"] == "60.00"
    assert fees[0]["fee_h2"] == "40.00"


def test_r20_honorary_overrides_age():
    members = [_make_member(status="honorary", birth_date="1960-01-01")]
    fees = compute_fees(members, CONFIG, [])
    assert fees[0]["class_h1"] == "honorary"
    assert fees[0]["class_h2"] == "honorary"


def test_r20_student_overrides_age():
    members = [_make_member(status="student", birth_date="1960-01-01")]
    fees = compute_fees(members, CONFIG, [])
    assert fees[0]["class_h1"] == "student"
    assert fees[0]["class_h2"] == "student"


def test_r20_pensioner_status_overrides_age():
    members = [_make_member(status="pensioner", birth_date="1990-01-01")]
    fees = compute_fees(members, CONFIG, [])
    assert fees[0]["class_h1"] == "pensioner"
    assert fees[0]["class_h2"] == "pensioner"


def test_r20_youth_becomes_adult_during_year():
    members = [_make_member(status="regular", birth_date="2008-06-15")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "youth"
    assert fees[0]["class_h2"] == "adult"




def test_r21_h2_only_member():
    members = [_make_member(joined="2026-07-01", left="2026-12-31")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == ""
    assert fees[0]["class_h2"] == "adult"
    assert fees[0]["fee_h1"] == "0.00"
    assert fees[0]["fee_h2"] == "60.00"
    assert fees[0]["fee"] == "60.00"


def test_r21_full_year_member():
    members = [_make_member(joined="2020-01-01", left="")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "adult"
    assert fees[0]["class_h2"] == "adult"
    assert fees[0]["fee_h1"] == "60.00"
    assert fees[0]["fee_h2"] == "60.00"
    assert fees[0]["fee"] == "120.00"


def test_r21_member_joined_after_h1_starts():
    members = [_make_member(joined="2026-07-15", left="")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == ""
    assert fees[0]["class_h2"] == "adult"
    assert fees[0]["fee_h1"] == "0.00"
    assert fees[0]["fee_h2"] == "60.00"


def test_r21_member_left_before_h2():
    members = [_make_member(joined="2020-01-01", left="2026-06-30")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "adult"
    assert fees[0]["class_h2"] == ""
    assert fees[0]["fee_h1"] == "60.00"
    assert fees[0]["fee_h2"] == "0.00"


def test_r21_class_on_first_day_of_half():
    members = [_make_member(joined="2026-03-01", left="")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "adult"
    assert fees[0]["class_h2"] == "adult"


def test_r22_no_discount():
    members = [_make_member()]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["discount"] == "0.00"
    assert fees[0]["fee"] == "120.00"


def test_r22_10_percent_discount():
    members = [_make_member()]
    discounts = [{"member_id": "M0001", "year": "2026", "percent": "10"}]
    fees = compute_fees(members, CONFIG, discounts)
    assert len(fees) == 1
    assert fees[0]["discount"] == "12.00"
    assert fees[0]["fee"] == "108.00"


def test_r22_20_percent_discount():
    members = [_make_member()]
    discounts = [{"member_id": "M0001", "year": "2026", "percent": "20"}]
    fees = compute_fees(members, CONFIG, discounts)
    assert len(fees) == 1
    assert fees[0]["discount"] == "24.00"
    assert fees[0]["fee"] == "96.00"


def test_r22_discount_with_half_year_fee():
    members = [_make_member(joined="2026-01-01", left="2026-06-30")]
    discounts = [{"member_id": "M0001", "year": "2026", "percent": "10"}]
    fees = compute_fees(members, CONFIG, discounts)
    assert len(fees) == 1
    assert fees[0]["discount"] == "6.00"
    assert fees[0]["fee"] == "54.00"


def test_r22_discount_rounding():
    members = [_make_member()]
    discounts = [{"member_id": "M0001", "year": "2026", "percent": "7"}]
    fees = compute_fees(members, CONFIG, discounts)
    assert len(fees) == 1
    assert fees[0]["discount"] == "8.40"


def test_r22_discount_for_honorary():
    members = [_make_member(status="honorary", birth_date="1950-01-01")]
    discounts = [{"member_id": "M0001", "year": "2026", "percent": "50"}]
    fees = compute_fees(members, CONFIG, discounts)
    assert len(fees) == 1
    assert fees[0]["discount"] == "0.00"
    assert fees[0]["fee"] == "0.00"


def test_r22_discount_only_for_correct_year():
    members = [_make_member()]
    discounts = [{"member_id": "M0001", "year": "2025", "percent": "50"}]
    fees = compute_fees(members, CONFIG, discounts)
    assert len(fees) == 1
    assert fees[0]["discount"] == "0.00"
    assert fees[0]["fee"] == "120.00"


def test_r23_family_cap_not_reached():
    m1 = _make_member(member_id="M0001", family_id="F001")
    m2 = _make_member(member_id="M0002", family_id="F001")
    fees = compute_fees([m1, m2], CONFIG, [])
    assert len(fees) == 2
    for f in fees:
        assert f["family_reduction"] == "0.00"
        assert f["fee"] == "120.00"


def test_r23_family_cap_exceeded_three_adults():
    m1 = _make_member(member_id="M0001", family_id="F004", birth_date="1970-01-01")
    m2 = _make_member(member_id="M0002", family_id="F004", birth_date="1972-01-01")
    m3 = _make_member(member_id="M0003", family_id="F004", birth_date="1975-01-01")
    fees = compute_fees([m1, m2, m3], CONFIG, [])
    assert len(fees) == 3
    fee_map = {f["member_id"]: f for f in fees}
    assert fee_map["M0003"]["family_reduction"] == "100.00"
    assert fee_map["M0003"]["fee"] == "20.00"
    assert fee_map["M0002"]["family_reduction"] == "0.00"
    assert fee_map["M0002"]["fee"] == "120.00"
    assert fee_map["M0001"]["family_reduction"] == "0.00"
    assert fee_map["M0001"]["fee"] == "120.00"


def test_r23_honorary_counts_zero():
    m1 = _make_member(member_id="M0001", family_id="F005")
    m2 = _make_member(member_id="M0002", family_id="F005", status="honorary", birth_date="1950-01-01")
    fees = compute_fees([m1, m2], CONFIG, [])
    assert len(fees) == 2
    for f in fees:
        assert f["family_reduction"] == "0.00"


def test_r23_youngest_member_reduced_first():
    m1 = _make_member(member_id="M0001", family_id="F007", birth_date="1960-01-01")
    m2 = _make_member(member_id="M0002", family_id="F007", birth_date="1965-01-01")
    m3 = _make_member(member_id="M0003", family_id="F007", birth_date="1970-01-01")
    fees = compute_fees([m1, m2, m3], CONFIG, [])
    fee_map = {f["member_id"]: f for f in fees}
    assert fee_map["M0003"]["family_reduction"] == "100.00"
    assert fee_map["M0003"]["fee"] == "20.00"
    assert fee_map["M0002"]["family_reduction"] == "0.00"
    assert fee_map["M0001"]["family_reduction"] == "0.00"


def test_r23_reduction_capped_at_zero():
    members = [_make_member()]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["family_reduction"] == "0.00"
    assert fees[0]["fee"] == "120.00"


def test_r23_two_families_independent():
    m1 = _make_member(member_id="M0001", family_id="F020", birth_date="1970-01-01")
    m2 = _make_member(member_id="M0002", family_id="F020", birth_date="1972-01-01")
    m3 = _make_member(member_id="M0003", family_id="F021", birth_date="1970-01-01")
    m4 = _make_member(member_id="M0004", family_id="F021", birth_date="1972-01-01")
    fees = compute_fees([m1, m2, m3, m4], CONFIG, [])
    assert len(fees) == 4
    for f in fees:
        assert f["family_reduction"] == "0.00"


def test_f10_output_columns():
    members = [_make_member()]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) >= 1
    expected_columns = ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2", "discount", "family_reduction", "fee"]
    for col in expected_columns:
        assert col in fees[0], "Missing column: " + col


def test_f10_sorted_by_member_id():
    m3 = _make_member(member_id="M0003")
    m1 = _make_member(member_id="M0001")
    m2 = _make_member(member_id="M0002")
    fees = compute_fees([m3, m1, m2], CONFIG, [])
    member_ids = [f["member_id"] for f in fees]
    assert member_ids == sorted(member_ids)


def test_f10_fee_calculation():
    members = [_make_member()]
    discounts = [{"member_id": "M0001", "year": "2026", "percent": "10"}]
    fees = compute_fees(members, CONFIG, discounts)
    assert len(fees) == 1
    f = fees[0]
    fee_h1 = float(f["fee_h1"])
    fee_h2 = float(f["fee_h2"])
    discount = float(f["discount"])
    family_reduction = float(f["family_reduction"])
    fee = float(f["fee"])
    assert fee == round(fee_h1 + fee_h2 - discount - family_reduction, 2)


def test_f10_year_field():
    members = [_make_member()]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["year"] == 2026


def test_f10_empty_class_for_unowed_half():
    members = [_make_member(joined="2026-07-01", left="")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    f = fees[0]
    assert f["class_h1"] == ""
    assert f["fee_h1"] == "0.00"
    assert f["class_h2"] == "adult"
    assert f["fee_h2"] == "60.00"


def test_f10_amounts_with_two_decimals():
    members = [_make_member()]
    fees = compute_fees(members, CONFIG, [])
    f = fees[0]
    for col in ["fee_h1", "fee_h2", "discount", "family_reduction", "fee"]:
        val = f[col]
        assert "." in val, col + " missing decimal point: " + val
        parts = val.split(".")
        assert len(parts[1]) == 2, col + " does not have exactly 2 decimals: " + val


def test_r21_class_changes_within_half():
    members = [_make_member(joined="2026-03-01", left="")]
    fees = compute_fees(members, CONFIG, [])
    assert len(fees) == 1
    assert fees[0]["class_h1"] == "adult"
    assert fees[0]["class_h2"] == "adult"
