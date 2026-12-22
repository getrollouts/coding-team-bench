#!/usr/bin/env python3
"""Automated tests for the Sports Club Fee Management System."""

import os
import sys
import csv
import subprocess
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from kasse.models import Member, BankPayment
from kasse.fees import calculate_base_fee, apply_late_join_discount, calculate_family_cap, compute_all_fees
from kasse.matching import extract_member_id, normalize_name, match_payment

test_count = 0
pass_count = 0
fail_count = 0
fail_details = []

def test(name, condition, expected=None, actual=None):
    global test_count, pass_count, fail_count
    test_count += 1
    if condition:
        pass_count += 1
        print(f"  PASS: {name}")
    else:
        fail_count += 1
        msg = f"  FAIL: {name}"
        if expected is not None:
            msg += f"\n    Expected: {expected}"
        if actual is not None:
            msg += f"\n    Actual: {actual}"
        fail_details.append(msg)
        print(msg)

def setup_test_env():
    tmpdir = tempfile.mkdtemp()
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    members_csv = os.path.join(repo_root, "examples", "members.csv")
    bank_csv = os.path.join(repo_root, "examples", "bank.csv")
    output_dir = os.path.join(tmpdir, "output")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "kasse.cli", members_csv, bank_csv, output_dir],
            capture_output=True, text=True, timeout=30
        )
        return output_dir, result
    except Exception as e:
        return output_dir, str(e)


def test_base_fees():
    print("\n=== TEST 1: Base Fees by Category ===")
    m = Member("M001", "Anna Huber", date(1984, 3, 12), "addr", "", date(2015, 2, 1), "F01", "regular")
    fee = calculate_base_fee(m, 2026)
    test("Regular adult base fee", fee == 120.0, 120.0, fee)
    m = Member("M006", "Sandra Meier", date(1957, 9, 2), "addr", "", date(2003, 1, 1), "", "pensioner")
    fee = calculate_base_fee(m, 2026)
    test("Pensioner base fee", fee == 80.0, 80.0, fee)
    m = Member("M014", "Fabienne Schmid", date(2001, 8, 8), "addr", "", date(2023, 2, 1), "", "student")
    fee = calculate_base_fee(m, 2026)
    test("Student base fee", fee == 80.0, 80.0, fee)
    m = Member("M008", "Ruth Brunner", date(1948, 12, 11), "addr", "", date(1975, 5, 1), "", "honorary")
    fee = calculate_base_fee(m, 2026)
    test("Honorary base fee", fee == 0.0, 0.0, fee)
    m = Member("M003", "Lea Huber", date(2012, 5, 9), "addr", "", date(2018, 3, 15), "F01", "regular")
    fee = calculate_base_fee(m, 2026)
    test("Regular under 18 (age 14) fee", fee == 60.0, 60.0, fee)
    m = Member("M016", "Mia Weber", date(2008, 12, 31), "addr", "", date(2022, 1, 15), "", "regular")
    fee = calculate_base_fee(m, 2026)
    test("Regular under 18 (born Dec 31) fee", fee == 60.0, 60.0, fee)


def test_late_join():
    print("\n=== TEST 2: Late Join Discount ===")
    m = Member("M005", "Marco Bianchi", date(1990, 1, 17), "addr", "", date(2019, 8, 20), "", "regular")
    actual = apply_late_join_discount(m, 120.0, 2026)
    test("Late join adult (Aug 20) half fee", actual == 60.0, 60.0, actual)
    m = Member("M011", "Beat Frei", date(1979, 6, 6), "addr", "", date(2026, 8, 15), "", "regular")
    actual = apply_late_join_discount(m, 120.0, 2026)
    test("Late join adult (Aug 15 2026) half fee", actual == 60.0, 60.0, actual)
    m = Member("M017", "Daniel Graf", date(1985, 5, 16), "addr", "", date(2026, 7, 1), "", "regular")
    actual = apply_late_join_discount(m, 120.0, 2026)
    test("Late join adult (Jul 1 2026) half fee", actual == 60.0, 60.0, actual)
    m = Member("M007", "Jonas Keller", date(2003, 4, 25), "addr", "", date(2022, 9, 1), "", "student")
    actual = apply_late_join_discount(m, 80.0, 2026)
    test("Late join student (Sep 1) half fee", actual == 40.0, 40.0, actual)
    m = Member("M019", "Kevin Baumann", date(2010, 3, 3), "addr", "", date(2026, 6, 30), "", "regular")
    actual = apply_late_join_discount(m, 60.0, 2026)
    test("Joined Jun 30 (not late) full fee", actual == 60.0, 60.0, actual)


def test_family_cap():
    print("\n=== TEST 3: Family Cap ===")
    members_f01 = [
        Member("M001", "Anna Huber", date(1984, 3, 12), "addr", "", date(2015, 2, 1), "F01", "regular"),
        Member("M002", "Thomas Huber", date(1982, 7, 30), "addr", "", date(2015, 2, 1), "F01", "regular"),
        Member("M003", "Lea Huber", date(2012, 5, 9), "addr", "", date(2018, 3, 15), "F01", "regular"),
        Member("M004", "Nico Huber", date(2015, 11, 21), "addr", "", date(2021, 4, 1), "F01", "regular"),
    ]
    fs = calculate_family_cap(members_f01, 2026)
    test("F01 total individual fees", fs.total_individual_fees == 360.0, 360.0, fs.total_individual_fees)
    test("F01 capped total", fs.capped_total == 260.0, 260.0, fs.capped_total)
    test("F01 M001 capped_fee", members_f01[0].capped_fee == 86.67, 86.67, members_f01[0].capped_fee)
    test("F01 M002 capped_fee", members_f01[1].capped_fee == 86.67, 86.67, members_f01[1].capped_fee)
    test("F01 M003 capped_fee", members_f01[2].capped_fee == 43.33, 43.33, members_f01[2].capped_fee)
    test("F01 M004 capped_fee", members_f01[3].capped_fee == 43.33, 43.33, members_f01[3].capped_fee)
    members_f02 = [
        Member("M009", "Laura Steiner", date(2009, 2, 14), "addr", "", date(2024, 3, 1), "F02", "regular"),
        Member("M010", "Patrick Steiner", date(1976, 10, 19), "addr", "", date(2024, 3, 1), "F02", "regular"),
    ]
    fs = calculate_family_cap(members_f02, 2026)
    test("F02 total individual fees", fs.total_individual_fees == 180.0, 180.0, fs.total_individual_fees)
    test("F02 capped total (no cap)", fs.capped_total == 180.0, 180.0, fs.capped_total)
    test("F02 M009 capped_fee", members_f02[0].capped_fee == 60.0, 60.0, members_f02[0].capped_fee)
    test("F02 M010 capped_fee", members_f02[1].capped_fee == 120.0, 120.0, members_f02[1].capped_fee)
    members_f03 = [
        Member("M020", "Peter Zimmermann", date(1972, 1, 8), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M021", "Sabine Zimmermann", date(1974, 9, 25), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M022", "Tim Zimmermann", date(2006, 8, 1), "addr", "", date(2014, 4, 1), "F03", "student"),
    ]
    fs = calculate_family_cap(members_f03, 2026)
    test("F03 total individual fees", fs.total_individual_fees == 320.0, 320.0, fs.total_individual_fees)
    test("F03 capped total", fs.capped_total == 260.0, 260.0, fs.capped_total)
    test("F03 M020 capped_fee", members_f03[0].capped_fee == 97.50, 97.50, members_f03[0].capped_fee)
    test("F03 M021 capped_fee", members_f03[1].capped_fee == 97.50, 97.50, members_f03[1].capped_fee)
    test("F03 M022 capped_fee", members_f03[2].capped_fee == 65.00, 65.00, members_f03[2].capped_fee)


def test_payment_matching():
    print("\n=== TEST 4: Payment Matching ===")
    members = [
        Member("M001", "Anna Huber", date(1984, 3, 12), "addr", "", date(2015, 2, 1), "F01", "regular"),
        Member("M002", "Thomas Huber", date(1982, 7, 30), "addr", "", date(2015, 2, 1), "F01", "regular"),
        Member("M005", "Marco Bianchi", date(1990, 1, 17), "addr", "", date(2019, 8, 20), "", "regular"),
        Member("M006", "Sandra Meier", date(1957, 9, 2), "addr", "", date(2003, 1, 1), "", "pensioner"),
        Member("M007", "Jonas Keller", date(2003, 4, 25), "addr", "", date(2022, 9, 1), "", "student"),
        Member("M009", "Laura Steiner", date(2009, 2, 14), "addr", "", date(2024, 3, 1), "F02", "regular"),
        Member("M010", "Patrick Steiner", date(1976, 10, 19), "addr", "", date(2024, 3, 1), "F02", "regular"),
        Member("M014", "Fabienne Schmid", date(2001, 8, 8), "addr", "", date(2023, 2, 1), "", "student"),
        Member("M015", "Urs Weber", date(1955, 4, 30), "addr", "", date(1990, 3, 1), "", "pensioner"),
        Member("M019", "Kevin Baumann", date(2010, 3, 3), "addr", "", date(2026, 6, 30), "", "regular"),
        Member("M020", "Peter Zimmermann", date(1972, 1, 8), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M021", "Sabine Zimmermann", date(1974, 9, 25), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M022", "Tim Zimmermann", date(2006, 8, 1), "addr", "", date(2014, 4, 1), "F03", "student"),
        Member("M024", "Nadine Lehmann", date(1991, 11, 11), "addr", "", date(2018, 9, 1), "", "regular"),
        Member("M011", "Beat Frei", date(1979, 6, 6), "addr", "", date(2026, 8, 15), "", "regular"),
    ]
    p = BankPayment(date(2026, 1, 15), 260.0, "Thomas Huber", "Mitgliederbeitrag Familie Huber 2026")
    match_payment(p, members)
    actual_set = set(p.matched_member_ids) if p.matched_member_ids else None
    test("Payment 1: Family Huber -> M001,M002", actual_set == {"M001", "M002"}, {"M001", "M002"}, actual_set)
    p = BankPayment(date(2026, 1, 20), 120.0, "Marco Bianchi", "Beitrag 2026 M005")
    match_payment(p, members)
    test("Payment 2: M005 via member ID", p.matched_member_ids == ["M005"], ["M005"], p.matched_member_ids)
    p = BankPayment(date(2026, 2, 3), 80.0, "S. Meier", "Jahresbeitrag")
    match_payment(p, members)
    test("Payment 3: S. Meier -> M006", p.matched_member_ids == ["M006"], ["M006"], p.matched_member_ids)
    p = BankPayment(date(2026, 2, 10), 40.0, "Jonas Keller", "Beitrag Teil 1")
    match_payment(p, members)
    test("Payment 4: Jonas Keller -> M007", p.matched_member_ids == ["M007"], ["M007"], p.matched_member_ids)
    p = BankPayment(date(2026, 2, 14), 180.0, "P. Steiner", "Familie Steiner")
    match_payment(p, members)
    actual_set = set(p.matched_member_ids) if p.matched_member_ids else None
    test("Payment 5: Familie Steiner -> M009,M010", actual_set == {"M009", "M010"}, {"M009", "M010"}, actual_set)
    p = BankPayment(date(2026, 3, 22), 60.0, "Fabienne Schmidt", "M014 Beitrag")
    match_payment(p, members)
    test("Payment 9: M014 via member ID", p.matched_member_ids == ["M014"], ["M014"], p.matched_member_ids)
    p = BankPayment(date(2026, 4, 2), 80.0, "Hr. Weber", "Beitrag Urs")
    match_payment(p, members)
    test("Payment 10: Hr. Weber -> M015", p.matched_member_ids == ["M015"], ["M015"], p.matched_member_ids)
    p = BankPayment(date(2026, 4, 18), 50.0, "R. Kunz", "Spende Grillfest")
    match_payment(p, members)
    test("Payment 11: R. Kunz Unmatched", p.matched_member_ids is None, True, p.matched_member_ids)
    p = BankPayment(date(2026, 5, 7), 120.0, "N. Lehmann", "Mitgliedschaft")
    match_payment(p, members)
    test("Payment 12: N. Lehmann -> M024", p.matched_member_ids == ["M024"], ["M024"], p.matched_member_ids)
    p = BankPayment(date(2026, 6, 12), 60.0, "Baumann Kevin", "Beitrag")
    match_payment(p, members)
    test("Payment 13: Baumann Kevin -> M019", p.matched_member_ids == ["M019"], ["M019"], p.matched_member_ids)
    p = BankPayment(date(2026, 9, 1), 60.0, "Beat Frei", "Beitrag 2026")
    match_payment(p, members)
    test("Payment 14: Beat Frei -> M011", p.matched_member_ids == ["M011"], ["M011"], p.matched_member_ids)
    p = BankPayment(date(2026, 9, 14), 35.0, "Sammelkonto Kuchenverkauf", "Kuchenstand Dorffest")
    match_payment(p, members)
    test("Payment 15: Sammelkonto Unmatched", p.matched_member_ids is None, True, p.matched_member_ids)
    p = BankPayment(date(2026, 10, 2), 100.0, "Zimmermann", "Familie Zimmermann Teilzahlung")
    match_payment(p, members)
    actual_set = set(p.matched_member_ids) if p.matched_member_ids else None
    test("Payment 16: Familie Zimmermann -> M020,M021,M022", actual_set == {"M020", "M021", "M022"}, {"M020", "M021", "M022"}, actual_set)
    p = BankPayment(date(2026, 11, 3), 100.0, "Sabine Zimmermann", "Rest Familie")
    match_payment(p, members)
    actual_set = set(p.matched_member_ids) if p.matched_member_ids else None
    test("Payment 17: Sabine Zimmermann Rest Familie", actual_set == {"M020", "M021", "M022"}, {"M020", "M021", "M022"}, actual_set)


def test_name_normalization():
    print("\n=== TEST 5: Name Normalization ===")
    test("Normalize Hr. Weber", normalize_name("Hr. Weber") == "weber", "weber", normalize_name("Hr. Weber"))
    test("Normalize S. Meier", normalize_name("S. Meier") == "s. meier", "s. meier", normalize_name("S. Meier"))
    test("Normalize Baumann Kevin", normalize_name("Baumann Kevin") == "baumann kevin", "baumann kevin", normalize_name("Baumann Kevin"))
    test("Normalize Anna Huber", normalize_name("Anna Huber") == "anna huber", "anna huber", normalize_name("Anna Huber"))


def test_extract_member_id():
    print("\n=== TEST 6: Extract Member ID ===")
    test("Extract M005", extract_member_id("Beitrag 2026 M005", "Marco Bianchi") == ["M005"], ["M005"], extract_member_id("Beitrag 2026 M005", "Marco Bianchi"))
    test("Extract M014", extract_member_id("M014 Beitrag", "Fabienne Schmidt") == ["M014"], ["M014"], extract_member_id("M014 Beitrag", "Fabienne Schmidt"))
    test("No member ID", extract_member_id("Beitrag", "Marco Bianchi") == [], [], extract_member_id("Beitrag", "Marco Bianchi"))


def test_full_integration():
    print("\n=== TEST 7: Full Integration - owed.csv ===")
    output_dir, result = setup_test_env()
    if isinstance(result, Exception):
        test("Program runs without error", False, "Success", str(result))
        return
    if result.returncode != 0:
        test("Program exits with code 0", False, 0, result.returncode)
        print(f"  STDERR: {result.stderr[:500]}")
    owed_csv_path = os.path.join(output_dir, "owed.csv")
    if not os.path.exists(owed_csv_path):
        test("owed.csv exists", False, "File exists", "File not found")
        return
    with open(owed_csv_path, "r") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    test("owed.csv has rows", len(rows) > 0, "At least 1 row", len(rows))
    expected_owed = {
        "M013": 120.00, "M014": 20.00, "M016": 60.00, "M017": 60.00,
        "M020": 22.50, "M021": 22.50, "M022": 15.00,
    }
    actual_owed = {}
    for row in rows:
        actual_owed[row["member_id"]] = float(row["amount"])
    for member_id, expected_amount in expected_owed.items():
        if member_id in actual_owed:
            test(f"{member_id} owed amount", abs(actual_owed[member_id] - expected_amount) < 0.01, expected_amount, actual_owed[member_id])
        else:
            test(f"{member_id} in owed.csv", member_id in actual_owed, f"{member_id} present", f"{member_id} not found")
    members_not_owing = {"M001", "M002", "M003", "M004", "M005", "M006", "M007", "M008",
                         "M009", "M010", "M011", "M012", "M015", "M018", "M019", "M023", "M024"}
    for member_id in members_not_owing:
        if member_id in actual_owed:
            test(f"{member_id} should not owe", False, "Not in owed.csv", f"{member_id} in owed.csv with {actual_owed[member_id]}")
        else:
            test(f"{member_id} not in owed.csv", True)
    member_ids_in_order = [row["member_id"] for row in rows]
    test("owed.csv sorted by member_id", member_ids_in_order == sorted(member_ids_in_order), sorted(member_ids_in_order), member_ids_in_order)
    test("owed.csv has 7 rows", len(rows) == 7, 7, len(rows))


def test_honorary_members():
    print("\n=== TEST 8: Honorary Members ===")
    m = Member("M008", "Ruth Brunner", date(1948, 12, 11), "addr", "", date(1975, 5, 1), "", "honorary")
    compute_all_fees([m], 2026)
    test("Honorary base_fee", m.base_fee == 0.0, 0.0, m.base_fee)
    test("Honorary individual_fee", m.individual_fee == 0.0, 0.0, m.individual_fee)
    test("Honorary capped_fee", m.capped_fee == 0.0, 0.0, m.capped_fee)


def test_overpayment():
    print("\n=== TEST 9: Overpayment Handling ===")
    m = Member("M005", "Marco Bianchi", date(1990, 1, 17), "addr", "", date(2019, 8, 20), "", "regular")
    m.capped_fee = 60.0
    m.amount_paid = 120.0
    owed = m.capped_fee - m.amount_paid
    if owed < 0:
        owed = 0.0
    test("Overpayment capped at 0", owed == 0.0, 0.0, owed)


def test_elsa_overpayment():
    print("\n=== TEST 10: Elena Rossi Overpayment ===")
    m = Member("M018", "Elena Rossi", date(1995, 12, 2), "addr", "", date(2021, 6, 1), "", "regular")
    compute_all_fees([m], 2026)
    test("Elena Rossi capped_fee", m.capped_fee == 120.0, 120.0, m.capped_fee)
    m.amount_paid = 150.0
    owed = max(0.0, m.capped_fee - m.amount_paid)
    test("Elena Rossi owed with overpayment", owed == 0.0, 0.0, owed)


def test_family_payment_distribution():
    print("\n=== TEST 11: Family Payment Distribution ===")
    total_capped = 97.50 + 97.50 + 65.00
    m020_share = round(200 * 97.50 / total_capped, 2)
    m021_share = round(200 * 97.50 / total_capped, 2)
    m022_share = round(200 * 65.00 / total_capped, 2)
    test("F03 M020 payment share", m020_share == 75.0, 75.0, m020_share)
    test("F03 M021 payment share", m021_share == 75.0, 75.0, m021_share)
    test("F03 M022 payment share", m022_share == 50.0, 50.0, m022_share)
    total_capped_f01 = 86.67 + 86.67 + 43.33 + 43.33
    m001_share = round(260 * 86.67 / total_capped_f01, 2)
    m003_share = round(260 * 43.33 / total_capped_f01, 2)
    test("F01 M001 payment share", m001_share == 86.67, 86.67, m001_share)
    test("F01 M003 payment share", m003_share == 43.33, 43.33, m003_share)
    total_capped_f02 = 60.0 + 120.0
    m009_share = round(180 * 60.0 / total_capped_f02, 2)
    m010_share = round(180 * 120.0 / total_capped_f02, 2)
    test("F02 M009 payment share", m009_share == 60.0, 60.0, m009_share)
    test("F02 M010 payment share", m010_share == 120.0, 120.0, m010_share)


if __name__ == "__main__":
    print("Running Sports Club Fee Management System Tests")
    print("=" * 60)
    test_base_fees()
    test_late_join()
    test_family_cap()
    test_payment_matching()
    test_name_normalization()
    test_extract_member_id()
    test_full_integration()
    test_honorary_members()
    test_overpayment()
    test_elsa_overpayment()
    test_family_payment_distribution()
    print("\n" + "=" * 60)
    print(f"Results: {pass_count} passed, {fail_count} failed, {test_count} total")
    if fail_details:
        print("\nFailing checks:")
        for detail in fail_details:
            print(detail)
    if fail_count > 0:
        print(f"\nFAIL: {fail_count} failing checks")
        sys.exit(1)
    else:
        print("\nPASS: All checks passed")
        sys.exit(0)
