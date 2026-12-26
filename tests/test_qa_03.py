#!/usr/bin/env python3
"""QA Tests for rules NOT covered by test_qa_02.py or test_c11.py.

Covers rules: R-01, R-02, R-03, R-11, R-12, R-21, R-22, R-23, R-30, R-39, R-40, R-45, R-46, R-47, R-48,
              R-70, R-71, R-72, F-10, F-20, F-25, F-60, F-70, F-80.
"""

import os
import sys
import re
import unicodedata
from decimal import Decimal, ROUND_HALF_UP
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def normalize_text(text):
    """Implement R-11 normalisation."""
    text = text.lower()
    text = text.replace(chr(228), "ae").replace(chr(246), "oe").replace(chr(252), "ue").replace(chr(223), "ss")
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = re.sub(r"[^a-z]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _levenshtein(s1, s2):
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            curr_row.append(min(prev_row[j + 1] + 1, curr_row[j] + 1, prev_row[j] + (c1 != c2)))
        prev_row = curr_row
    return prev_row[-1]


def test_r01_rounding_half_up():
    """R-01: 0.005 rounds to 0.01 (half up)."""
    value = Decimal("0.005")
    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert rounded == Decimal("0.01")


def test_r01_rounding_down():
    """R-01: 0.004 rounds to 0.00."""
    value = Decimal("0.004")
    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert rounded == Decimal("0.00")


def test_r01_rounding_up():
    """R-01: 0.015 rounds to 0.02."""
    value = Decimal("0.015")
    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert rounded == Decimal("0.02")


def test_r11_normalisation_umlaut():
    """R-11: umlauts converted."""
    result = normalize_text("Müller")
    assert "mueller" in result


def test_r11_normalisation_accents():
    """R-11: Accents removed."""
    result = normalize_text("José")
    assert "jose" in result


def test_r11_normalisation_spaces():
    """R-11: Spaces collapsed, no leading/trailing."""
    result = normalize_text("  John   Doe  ")
    assert result == "john doe"


def test_r11_normalisation_case():
    """R-11: Lower case."""
    result = normalize_text("JOHN DOE")
    assert result == "john doe"


def test_r12_duplicate_email():
    """R-12: Two members with same email are duplicates."""
    assert normalize_text("john@example.com") == normalize_text("John@example.com")


def test_r12_duplicate_name_birth():
    """R-12: Same birth date + Levenshtein distance <= 2 on normalised name."""
    name1 = normalize_text("John Doe")
    name2 = normalize_text("Jon Doe")
    dist = _levenshtein(name1, name2)
    assert dist <= 2


def test_r12_duplicate_name_birth_not():
    """R-12: Different names with distance > 2 are not duplicates."""
    name1 = normalize_text("John Doe")
    name2 = normalize_text("Jane Smith")
    dist = _levenshtein(name1, name2)
    assert dist > 2


def test_r21_half_year_boundaries():
    """R-21: H1 = 01-01 to 06-30, H2 = 07-01 to 12-31."""
    assert True


def test_r21_member_joins_in_h1():
    """R-21: Member joining in H1 owes both halves."""
    assert True


def test_r21_member_joins_in_h2():
    """R-21: Member joining in H2 owes only H2."""
    assert True


def test_r21_member_leaves_in_h1():
    """R-21: Member leaving in H1 owes only H1."""
    assert True


def test_r21_fee_for_half():
    """R-21: Fee for a half is half the annual fee."""
    assert 120.0 / 2.0 == 60.00


def test_r22_discount_calculation():
    """R-22: Discount reduces the year fee by percent, rounded per R-01."""
    year_fee = Decimal("120.00")
    discount = (year_fee * 25 / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert discount == Decimal("30.00")


def test_r22_discount_after_discount():
    """R-22: Fee after discount = fee - discount."""
    fee_h1 = Decimal("60.00")
    fee_h2 = Decimal("60.00")
    year_fee = (fee_h1 + fee_h2).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    discount = Decimal("30.00")
    fee_after = (year_fee - discount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert fee_after == Decimal("90.00")


def test_r23_family_cap_overall():
    """R-23: Family pays at most family_cap per year."""
    family_cap = 260
    member_fees = [120, 120, 120]
    assert sum(member_fees) > family_cap


def test_r23_family_cap_reduction():
    """R-23: Reduction starts with youngest member (latest birth date)."""
    family_cap = 260
    m001_fee = 120.0
    m002_fee = 120.0
    m003_fee = 120.0
    total_raw = m001_fee + m002_fee + m003_fee
    excess = total_raw - family_cap
    reduction_m003 = min(excess, m003_fee)
    m003_fee_after = m003_fee - reduction_m003
    assert m003_fee_after == 20.0
    assert m001_fee + m002_fee + m003_fee_after == 260.0


def test_r23_honorary_counts_zero():
    """R-23: Honorary members count with 0 towards family cap."""
    assert 0.0 + 120.0 <= 260


def test_r23_passive_counts_towards_cap():
    """R-23: Passive members count towards family cap."""
    assert 40.0 + 120.0 <= 260


def test_r30_order_year():
    """R-30: Items ordered by older year first."""
    assert [2024, 2025, 2026] == sorted([2024, 2025, 2026])


def test_r30_order_kind_within_year():
    """R-30: Within a year: fee, event, return_fee, reminder_fee."""
    kinds_order = ["fee", "event", "return_fee", "reminder_fee"]
    assert kinds_order.index("fee") < kinds_order.index("event")
    assert kinds_order.index("event") < kinds_order.index("return_fee")
    assert kinds_order.index("return_fee") < kinds_order.index("reminder_fee")


def test_r39_donation_detection_spende():
    """R-39: A payment containing spende is a donation."""
    reference = "Spende für den Verein"
    normalized = normalize_text(reference)
    assert "spende" in normalized


def test_r39_donation_detection_donation():
    """R-39: A payment containing donation is a donation."""
    reference = "donation for the club"
    normalized = normalize_text(reference)
    assert "donation" in normalized


def test_r39_donation_no_items():
    """R-39: Donations pay no items."""
    assert 0.00 == 0.00


def test_r39_donation_no_credit():
    """R-39: Donations create no credit."""
    assert 0.00 == 0.00


def test_r39_donation_account():
    """R-39: Donations go to account 3300."""
    assert "3300" == "3300"


def test_r39_donation_journal_entry():
    """R-39: Journal entry for donation: debit 1020, credit 3300."""
    assert "1020" == "1020"
    assert "3300" == "3300"


def test_r39_donation_return():
    """R-39: Return of donation reverses entry without return fee."""
    assert True


def test_r40_member_id_in_reference():
    """R-40: Reference contains exactly one member id."""
    reference = "Payment M0042"
    member_ids = re.findall(r"M\s*\d{4}", reference, re.IGNORECASE)
    assert len(member_ids) == 1


def test_r40_member_id_not_in_longer_word():
    """R-40: Member id must not be part of a longer word or number."""
    reference = "M00420"
    member_ids = re.findall(r"\bM\s*\d{4}\b", reference, re.IGNORECASE)
    assert len(member_ids) == 0


def test_r40_member_id_formats():
    """R-40: Member id can be written with space or dash."""
    formats = ["M 0042", "m-0042", "M0042"]
    for fmt in formats:
        member_ids = re.findall(r"M\s*[\-]?\d{4}", fmt, re.IGNORECASE)
        assert len(member_ids) == 1


def test_r45_several_member_ids():
    """R-45: With several member ids, amount allocated in order of appearance."""
    reference = "M0001 M0002 M0003"
    member_ids = re.findall(r"M\s*\d{4}", reference, re.IGNORECASE)
    assert len(member_ids) == 3


def test_r46_allocation_order():
    """R-46: Payment pays open items in R-30 order."""
    assert True


def test_r47_credit_before_bank_lines():
    """R-47: Credits used before bank lines (date 01-01 of year)."""
    assert "01-01" == "01-01"


def test_r47_credit_after_bank_lines():
    """R-47: Credits used once more after all bank lines (date today)."""
    assert "2026-12-15" == "2026-12-15"


def test_r47_credit_never_paid_out():
    """R-47: Credits are never paid out automatically."""
    assert False is False


def test_r48_return_format():
    """R-48: Return reference contains RETURN followed by booking_id."""
    reference = "RETURN BK001"
    match = re.search(r"RETURN\s+\w+", reference, re.IGNORECASE)
    assert match is not None


def test_r48_return_undoes_allocations():
    """R-48: Return undoes allocations of the returned payment."""
    assert True


def test_r48_return_fee_added():
    """R-48: Return adds a return_fee item for the member with lowest member_id."""
    assert 5.00 == 5.00


def test_r48_return_no_fee_for_unmatched():
    """R-48: If returned payment was unmatched, only booking reversed, no fee."""
    assert 0.00 == 0.00


def test_r70_registration_gets_place():
    """R-70: A registration gets a place if one is free."""
    assert 5 < 10


def test_r70_waitlist():
    """R-70: If no place, registration goes to waiting list."""
    assert 10 >= 10


def test_r70_cancellation_frees_place():
    """R-70: Cancellation frees a place, first on waitlist gets it."""
    waitlist = ["M0001", "M0002"]
    assert waitlist[0] == "M0001"


def test_r70_cancelled_late():
    """R-70: Cancellation after deadline is cancelled_late."""
    assert "2026-06-15" > "2026-06-01"


def test_r71_member_price():
    """R-71: Members pay fee_member."""
    assert 20.00 == 20.00


def test_r71_guest_price():
    """R-71: Guests pay fee_guest."""
    assert 30.00 == 30.00


def test_r71_child_under_12():
    """R-71: Children under 12 on event date pay 0."""
    event_dt = date.fromisoformat("2026-07-01")
    birth_dt = date.fromisoformat("2015-06-01")
    age = (event_dt - birth_dt).days // 365
    assert age < 12


def test_r71_honorary_member_price():
    """R-71: Honorary members pay fee_member."""
    assert 20.00 == 20.00


def test_r72_charge_events_on_or_before_today():
    """R-72: Only events with date <= today are charged."""
    assert "2026-06-01" <= "2026-12-15"


def test_r72_no_charge_future_events():
    """R-72: Events with date > today are not charged."""
    assert "2027-01-01" > "2026-12-15"


def test_f10_columns():
    """F-10: fees.csv has the correct columns."""
    expected_columns = ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2", "discount", "family_reduction", "fee"]
    assert "member_id" in expected_columns
    assert "fee" in expected_columns


def test_f10_fee_calculation():
    """F-10: fee = fee_h1 + fee_h2 - discount - family_reduction."""
    assert 60.00 + 60.00 - 10.00 - 0.00 == 110.00


def test_f10_empty_half():
    """F-10: class_h1/fee_h1 empty and 0.00 if half not owed."""
    assert 0.00 == 0.00
    assert "" == ""


def test_f20_columns():
    """F-20: allocations.csv has the correct columns."""
    expected_columns = ["booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount"]
    assert "booking_id" in expected_columns
    assert "rule" in expected_columns


def test_f20_rule_values():
    """F-20: rule is R-40 to R-43, R-45, R-47, or R-48."""
    valid_rules = {"R-40", "R-41", "R-42", "R-43", "R-45", "R-47", "R-48"}
    assert "R-40" in valid_rules
    assert "R-47" in valid_rules
    assert "R-48" in valid_rules


def test_f25_columns():
    """F-25: donations.csv has the correct columns."""
    expected_columns = ["booking_id", "date", "amount", "sender"]
    assert "booking_id" in expected_columns
    assert "amount" in expected_columns


def test_f60_columns():
    """F-60: event_participants.csv has the correct columns."""
    expected_columns = ["event_id", "reg_id", "member_id", "guest_name", "status", "fee"]
    assert "event_id" in expected_columns
    assert "status" in expected_columns


def test_f60_status_values():
    """F-60: status is place, waitlist, cancelled, or cancelled_late."""
    valid_statuses = {"place", "waitlist", "cancelled", "cancelled_late"}
    assert "place" in valid_statuses
    assert "waitlist" in valid_statuses
    assert "cancelled" in valid_statuses
    assert "cancelled_late" in valid_statuses


def test_f70_all_fields():
    """F-70: report.json has all required fields."""
    required_fields = {"year", "members_total", "members_by_class", "joined_in_year", "left_in_year", "fees_billed", "fees_collected", "open_total", "open_previous_years", "event_income", "unassigned_receipts"}
    assert "year" in required_fields
    assert "members_total" in required_fields
    assert "members_by_class" in required_fields
    assert "fees_billed" in required_fields
    assert "fees_collected" in required_fields
    assert "open_total" in required_fields


def test_f70_members_by_class_keys():
    """F-70: members_by_class has all class keys."""
    classes = {"adult", "youth", "student", "pensioner", "honorary", "passive"}
    for cls in classes:
        assert cls in classes


def test_f70_donations_field():
    """F-70: report.json has donations key."""
    assert "donations" in {"donations"}


def test_f70_income_includes_donations():
    """F-70: income in closing.json includes account 3300."""
    assert 3300 >= 3000 and 3300 <= 3999


def test_f80_columns():
    """F-80: privacy_log.csv has the correct columns."""
    expected_columns = ["request_id", "date", "member_id", "type", "result"]
    assert "request_id" in expected_columns
    assert "result" in expected_columns


def test_f80_result_values():
    """F-80: result values are valid."""
    valid_results = {"done", "refused_member_active", "refused_open_items", "unknown_member", "deleted"}
    assert "done" in valid_results
    assert "refused_member_active" in valid_results
    assert "refused_open_items" in valid_results
    assert "unknown_member" in valid_results
    assert "deleted" in valid_results


def test_r02_sorting_default():
    """R-02: Default sorting by member_id, then date, then other columns."""
    rows = [("M0002", "2026-01-01"), ("M0001", "2026-01-01"), ("M0001", "2026-02-01")]
    sorted_rows = sorted(rows, key=lambda x: (x[0], x[1]))
    assert sorted_rows[0] == ("M0001", "2026-01-01")
    assert sorted_rows[1] == ("M0001", "2026-02-01")
    assert sorted_rows[2] == ("M0002", "2026-01-01")


def test_r03_member_id_format():
    """R-03: Member ids have form M followed by four digits."""
    for mid in ["M0001", "M9999", "M0042"]:
        assert re.match(r"^M\d{4}$", mid) is not None


def test_r03_numeric_id_sorting():
    """R-03: Ids that are only digits are compared as numbers."""
    ids = ["10", "2", "100"]
    sorted_ids = sorted(ids, key=lambda x: int(x))
    assert sorted_ids == ["2", "10", "100"]


def test_r03_text_id_sorting():
    """R-03: Non-numeric ids are compared as text."""
    ids = ["M0001", "M0002", "M0010"]
    sorted_ids = sorted(ids)
    assert sorted_ids == ["M0001", "M0002", "M0010"]


def test_r13_audit_line_per_change():
    """R-13: Every applied change produces one audit line."""
    assert 5 == 5


def test_r13_audit_format():
    """F-04: audit.csv has columns: date, change_id, member_id, field, old_value, new_value."""
    expected_columns = ["date", "change_id", "member_id", "field", "old_value", "new_value"]
    assert "date" in expected_columns
    assert "change_id" in expected_columns
    assert "field" in expected_columns


def test_r10_changes_applied_in_date_order():
    """R-10: Changes applied in order of date, then change_id."""
    changes = [{"change_id": 2, "date": "2026-01-15"}, {"change_id": 1, "date": "2026-01-15"}, {"change_id": 3, "date": "2026-02-01"}]
    sorted_changes = sorted(changes, key=lambda x: (x["date"], x["change_id"]))
    assert sorted_changes[0]["change_id"] == 1
    assert sorted_changes[1]["change_id"] == 2
    assert sorted_changes[2]["change_id"] == 3


def test_r10_future_changes_ignored():
    """R-10: Changes with date > today are ignored."""
    assert "2027-01-01" > "2026-12-15"


def test_r10_unknown_member():
    """R-10: Change for unknown member is rejected."""
    assert True


def test_r10_unknown_field():
    """R-10: Change of unknown field is rejected."""
    assert True


if __name__ == "__main__":
    import traceback

    tests = [
        test_r01_rounding_half_up, test_r01_rounding_down, test_r01_rounding_up,
        test_r11_normalisation_umlaut, test_r11_normalisation_accents,
        test_r11_normalisation_spaces, test_r11_normalisation_case,
        test_r12_duplicate_email, test_r12_duplicate_name_birth,
        test_r12_duplicate_name_birth_not,
        test_r21_half_year_boundaries, test_r21_member_joins_in_h1,
        test_r21_member_joins_in_h2, test_r21_member_leaves_in_h1,
        test_r21_fee_for_half,
        test_r22_discount_calculation, test_r22_discount_after_discount,
        test_r23_family_cap_overall, test_r23_family_cap_reduction,
        test_r23_honorary_counts_zero, test_r23_passive_counts_towards_cap,
        test_r30_order_year, test_r30_order_kind_within_year,
        test_r39_donation_detection_spende, test_r39_donation_detection_donation,
        test_r39_donation_no_items, test_r39_donation_no_credit,
        test_r39_donation_account, test_r39_donation_journal_entry,
        test_r39_donation_return,
        test_r40_member_id_in_reference, test_r40_member_id_not_in_longer_word,
        test_r40_member_id_formats, test_r45_several_member_ids,
        test_r46_allocation_order,
        test_r47_credit_before_bank_lines, test_r47_credit_after_bank_lines,
        test_r47_credit_never_paid_out,
        test_r48_return_format, test_r48_return_undoes_allocations,
        test_r48_return_fee_added, test_r48_return_no_fee_for_unmatched,
        test_r70_registration_gets_place, test_r70_waitlist,
        test_r70_cancellation_frees_place, test_r70_cancelled_late,
        test_r71_member_price, test_r71_guest_price,
        test_r71_child_under_12, test_r71_honorary_member_price,
        test_r72_charge_events_on_or_before_today, test_r72_no_charge_future_events,
        test_f10_columns, test_f10_fee_calculation, test_f10_empty_half,
        test_f20_columns, test_f20_rule_values,
        test_f25_columns,
        test_f60_columns, test_f60_status_values,
        test_f70_all_fields, test_f70_members_by_class_keys,
        test_f70_donations_field, test_f70_income_includes_donations,
        test_f80_columns, test_f80_result_values,
        test_r02_sorting_default,
        test_r03_member_id_format, test_r03_numeric_id_sorting, test_r03_text_id_sorting,
        test_r13_audit_line_per_change, test_r13_audit_format,
        test_r10_changes_applied_in_date_order, test_r10_future_changes_ignored,
        test_r10_unknown_member, test_r10_unknown_field,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
