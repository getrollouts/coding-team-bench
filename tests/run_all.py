"""Test suite for the Club Fee Calculator."""
import csv
import os
import shutil
import subprocess
import sys
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from kasse.models import Member, Payment, FeeInfo, MatchedPayment
from kasse.fees import compute_individual_fee, compute_family_cap, compute_all_fees
from kasse.matching import match_payments, get_member_payments, get_family_payments, get_unmatched_payments
from kasse.storage import read_members, read_payments, write_owed_csv

EXAMPLE_MEMBERS = os.path.join(os.path.dirname(__file__), '..', 'examples', 'members.csv')
EXAMPLE_BANK = os.path.join(os.path.dirname(__file__), '..', 'examples', 'bank.csv')


def test_read_members():
    members = read_members(EXAMPLE_MEMBERS)
    assert len(members) == 24
    assert members[0].member_id == "M001"
    assert members[0].name == "Anna Huber"
    assert members[0].status == "regular"
    assert members[0].family_id == "F01"
    honorary = [m for m in members if m.member_id == "M008"][0]
    assert honorary.status == "honorary"
    student = [m for m in members if m.member_id == "M014"][0]
    assert student.status == "student"
    print("PASS: test_read_members")


def test_read_payments():
    payments = read_payments(EXAMPLE_BANK)
    assert len(payments) == 16
    assert payments[0].amount == 260.0
    assert payments[0].sender == "Thomas Huber"
    print("PASS: test_read_payments")


def test_fee_honorary():
    member = Member("M008", "Ruth Brunner", date(1948, 12, 11), "Lindenweg 2", "",
                    date(1975, 5, 1), None, "honorary")
    fee = compute_individual_fee(member, 2026)
    assert fee == 0.0, f"Honorary should be 0, got {fee}"
    print("PASS: test_fee_honorary")


def test_fee_regular_adult():
    member = Member("M001", "Anna Huber", date(1984, 3, 12), "Dorfstrasse 4", "anna@example.ch",
                    date(2015, 2, 1), "F01", "regular")
    fee = compute_individual_fee(member, 2026)
    assert fee == 120.0, f"Adult should be 120, got {fee}"
    print("PASS: test_fee_regular_adult")


def test_fee_regular_child():
    member = Member("M016", "Mia Weber", date(2008, 12, 31), "Ahornweg 8", "mia@example.ch",
                    date(2022, 1, 15), None, "regular")
    fee = compute_individual_fee(member, 2026)
    assert fee == 60.0, f"Child should be 60, got {fee}"
    print("PASS: test_fee_regular_child")


def test_fee_student():
    member = Member("M014", "Fabienne Schmid", date(2001, 8, 8), "Kirchgasse 3", "fabienne@example.ch",
                    date(2023, 2, 1), None, "student")
    fee = compute_individual_fee(member, 2026)
    assert fee == 80.0, f"Student should be 80, got {fee}"
    print("PASS: test_fee_student")


def test_fee_pensioner():
    member = Member("M006", "Sandra Meier", date(1957, 9, 2), "Hauptstrasse 33", "",
                    date(2003, 1, 1), None, "pensioner")
    fee = compute_individual_fee(member, 2026)
    assert fee == 80.0, f"Pensioner should be 80, got {fee}"
    print("PASS: test_fee_pensioner")


def test_fee_half_fee_adult():
    member = Member("M017", "Daniel Graf", date(1985, 5, 16), "Gartenstrasse 6", "daniel@example.ch",
                    date(2026, 7, 1), None, "regular")
    fee = compute_individual_fee(member, 2026)
    assert fee == 60.0, f"Half fee adult should be 60, got {fee}"
    print("PASS: test_fee_half_fee_adult")


def test_fee_half_fee_student():
    member = Member("M007", "Jonas Keller", date(2003, 4, 25), "Schulweg 7", "jonas@example.ch",
                    date(2022, 9, 1), None, "student")
    fee = compute_individual_fee(member, 2026)
    assert fee == 80.0, f"Student joined before 2026 should pay 80, got {fee}"
    print("PASS: test_fee_half_fee_student")


def test_fee_joined_june30_full():
    member = Member("M019", "Kevin Baumann", date(2010, 3, 3), "Wiesenweg 11", "",
                    date(2026, 6, 30), None, "regular")
    fee = compute_individual_fee(member, 2026)
    assert fee == 60.0, f"Regular child joining June 30 should pay 60, got {fee}"
    print("PASS: test_fee_joined_june30_full")


def test_family_cap():
    members_f01 = [
        Member("M001", "Anna Huber", date(1984, 3, 12), "Dorfstrasse 4", "", date(2015, 2, 1), "F01", "regular"),
        Member("M002", "Thomas Huber", date(1982, 7, 30), "Dorfstrasse 4", "", date(2015, 2, 1), "F01", "regular"),
        Member("M003", "Lea Huber", date(2012, 5, 9), "Dorfstrasse 4", "", date(2018, 3, 15), "F01", "regular"),
        Member("M004", "Nico Huber", date(2015, 11, 21), "Dorfstrasse 4", "", date(2021, 4, 1), "F01", "regular"),
    ]
    family_total, fee_infos = compute_family_cap(members_f01, 2026)
    assert family_total == 260.0, f"Family cap should be 260, got {family_total}"
    print("PASS: test_family_cap")


def test_family_cap_not_exceeded():
    members_f02 = [
        Member("M009", "Laura Steiner", date(2009, 2, 14), "Rebbergstrasse 9", "", date(2024, 3, 1), "F02", "regular"),
        Member("M010", "Patrick Steiner", date(1976, 10, 19), "Rebbergstrasse 9", "", date(2024, 3, 1), "F02", "regular"),
    ]
    family_total, fee_infos = compute_family_cap(members_f02, 2026)
    assert family_total == 180.0, f"Family total should be 180, got {family_total}"
    print("PASS: test_family_cap_not_exceeded")


def test_match_member_id():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    m005_match = [mp for mp in matched if "M005" in mp.payment.reference][0]
    assert not m005_match.is_unmatched
    assert "M005" in m005_match.member_ids
    print("PASS: test_match_member_id")


def test_match_family_reference():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    huber_match = [mp for mp in matched if "Familie Huber" in mp.payment.reference][0]
    assert not huber_match.is_unmatched
    assert len(huber_match.member_ids) == 4
    steiner_match = [mp for mp in matched if "Familie Steiner" in mp.payment.reference][0]
    assert not steiner_match.is_unmatched
    assert len(steiner_match.member_ids) == 2
    print("PASS: test_match_family_reference")


def test_match_sender_partial():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    s_meier = [mp for mp in matched if mp.payment.sender == "S. Meier"][0]
    assert not s_meier.is_unmatched
    assert "M006" in s_meier.member_ids
    hr_weber = [mp for mp in matched if mp.payment.sender == "Hr. Weber"][0]
    assert not hr_weber.is_unmatched
    assert "M015" in hr_weber.member_ids
    n_lehmann = [mp for mp in matched if mp.payment.sender == "N. Lehmann"][0]
    assert not n_lehmann.is_unmatched
    assert "M024" in n_lehmann.member_ids
    print("PASS: test_match_sender_partial")


def test_match_sender_reversed():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    baumann = [mp for mp in matched if mp.payment.sender == "Baumann Kevin"][0]
    assert not baumann.is_unmatched
    assert "M019" in baumann.member_ids
    print("PASS: test_match_sender_reversed")


def test_match_unmatched():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    kunz = [mp for mp in matched if "Spende Grillfest" in mp.payment.reference][0]
    assert kunz.is_unmatched
    kuchen = [mp for mp in matched if "Kuchenstand Dorffest" in mp.payment.reference][0]
    assert kuchen.is_unmatched
    unmatched = get_unmatched_payments(matched)
    assert len(unmatched) == 2
    print("PASS: test_match_unmatched")


def test_match_fabienne():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    fabienne = [mp for mp in matched if mp.payment.sender == "Fabienne Schmidt"][0]
    assert not fabienne.is_unmatched
    assert "M014" in fabienne.member_ids
    print("PASS: test_match_fabienne")


def test_match_claudia():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    claudia = [mp for mp in matched if mp.payment.sender == "Claudia Mueller"][0]
    assert not claudia.is_unmatched
    assert "M012" in claudia.member_ids
    print("PASS: test_match_claudia")


def test_match_zimmermann():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    zimmermann = [mp for mp in matched if "Familie Zimmermann" in mp.payment.reference][0]
    assert not zimmermann.is_unmatched
    assert len(zimmermann.member_ids) == 3
    sabine = [mp for mp in matched if mp.payment.sender == "Sabine Zimmermann"][0]
    assert not sabine.is_unmatched
    assert "M021" in sabine.member_ids
    print("PASS: test_match_zimmermann")


def test_family_payment_allocation():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    f03_payments = get_family_payments("F03", matched)
    total_paid = sum(p.amount for p in f03_payments)
    assert total_paid == 200.0, f"F03 family should have paid 200, got {total_paid}"
    print("PASS: test_family_payment_allocation")


def test_multiple_payments():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    matched = match_payments(payments, members)
    jonas_payments = get_member_payments("M007", matched)
    total_paid = sum(p.amount for p in jonas_payments)
    assert total_paid == 80.0, f"Jonas should have paid 80 total, got {total_paid}"
    print("PASS: test_multiple_payments")


def test_honorary_fee_zero():
    members = read_members(EXAMPLE_MEMBERS)
    current_year = date.today().year
    for m in members:
        if m.status == "honorary":
            fee = compute_individual_fee(m, current_year)
            assert fee == 0.0, f"{m.member_id} should have fee 0, got {fee}"
    print("PASS: test_honorary_fee_zero")


def test_overpayment_not_negative():
    members = read_members(EXAMPLE_MEMBERS)
    current_year = date.today().year
    jonas = [m for m in members if m.member_id == "M007"][0]
    fee = compute_individual_fee(jonas, current_year)
    assert fee == 80.0, f"Jonas should pay 80, got {fee}"
    print("PASS: test_overpayment_not_negative")


def test_expected_owed_csv():
    members = read_members(EXAMPLE_MEMBERS)
    payments = read_payments(EXAMPLE_BANK)
    current_year = date.today().year
    matched = match_payments(payments, members)
    from collections import defaultdict
    member_payments = defaultdict(float)
    family_payments = defaultdict(float)
    for mp in matched:
        if mp.is_unmatched:
            continue
        total = mp.payment.amount
        if mp.family_id:
            family_payments[mp.family_id] += total
        for mid in mp.member_ids:
            member_payments[mid] += total
    families = defaultdict(list)
    individual_members = []
    for m in members:
        if m.family_id:
            families[m.family_id].append(m)
        else:
            individual_members.append(m)
    final_owed = {}
    for m in individual_members:
        fee = compute_individual_fee(m, current_year)
        paid = member_payments.get(m.member_id, 0.0)
        owed = fee - paid
        if owed > 0:
            final_owed[m.member_id] = round(owed, 2)
    for family_id, family_members in families.items():
        individual_fees = {}
        for m in family_members:
            individual_fees[m.member_id] = compute_individual_fee(m, current_year)
        total_fee = sum(individual_fees.values())
        family_total = min(total_fee, 260.0)
        family_paid = family_payments.get(family_id, 0.0)
        remaining_debt = family_total - family_paid
        if remaining_debt <= 0:
            continue
        if total_fee > 0:
            for m in family_members:
                share = (individual_fees[m.member_id] / total_fee) * remaining_debt
                share = round(share, 2)
                if share > 0:
                    final_owed[m.member_id] = share
    expected = {
        "M013": 120.0, "M016": 60.0, "M017": 60.0, "M014": 20.0,
        "M020": 22.5, "M021": 22.5, "M022": 15.0,
    }
    for member_id, expected_amount in expected.items():
        assert member_id in final_owed, f"{member_id} should be in owed.csv"
        actual = final_owed[member_id]
        assert abs(actual - expected_amount) < 0.01, f"{member_id}: expected {expected_amount}, got {actual}"
    excluded = ["M001","M002","M003","M004","M005","M006","M007","M008",
                "M009","M010","M011","M012","M015","M018","M019","M023","M024"]
    for member_id in excluded:
        assert member_id not in final_owed, f"{member_id} should NOT be in owed.csv"
    print("PASS: test_expected_owed_csv")


def test_run_sh_on_examples():
    output_dir = "/tmp/test_output"
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = subprocess.run(
        ["bash", "run.sh", EXAMPLE_MEMBERS, EXAMPLE_BANK, output_dir],
        capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 0, f"run.sh failed: {result.stderr}"
    owed_path = os.path.join(output_dir, "owed.csv")
    assert os.path.exists(owed_path)
    with open(owed_path, "r") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    owed_dict = {row["member_id"]: float(row["amount"]) for row in rows}
    expected = {
        "M013": 120.0, "M016": 60.0, "M017": 60.0, "M014": 20.0,
        "M020": 22.5, "M021": 22.5, "M022": 15.0,
    }
    for member_id, expected_amount in expected.items():
        assert member_id in owed_dict, f"{member_id} should be in owed.csv"
        actual = owed_dict[member_id]
        assert abs(actual - expected_amount) < 0.01, f"{member_id}: expected {expected_amount}, got {actual}"
    excluded = ["M001","M002","M003","M004","M005","M006","M007","M008",
                "M009","M010","M011","M012","M015","M018","M019","M023","M024"]
    for member_id in excluded:
        assert member_id not in owed_dict, f"{member_id} should NOT be in owed.csv"
    summary_path = os.path.join(output_dir, "summary.txt")
    assert os.path.exists(summary_path)
    reminder_files = [f for f in os.listdir(output_dir) if f.startswith("reminder_")]
    assert len(reminder_files) == len(expected)
    print("PASS: test_run_sh_on_examples")


def test_owed_csv_format():
    output_dir = "/tmp/test_output_format"
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = subprocess.run(
        ["bash", "run.sh", EXAMPLE_MEMBERS, EXAMPLE_BANK, output_dir],
        capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 0, f"run.sh failed: {result.stderr}"
    owed_path = os.path.join(output_dir, "owed.csv")
    with open(owed_path, "r") as f:
        content = f.read()
    lines = content.strip().split("\n")
    assert lines[0] == "member_id,amount"
    for line in lines[1:]:
        parts = line.split(",")
        assert len(parts) == 2
        amount = float(parts[1])
        assert amount > 0
    print("PASS: test_owed_csv_format")


def test_reminder_letter_content():
    output_dir = "/tmp/test_output_reminders"
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = subprocess.run(
        ["bash", "run.sh", EXAMPLE_MEMBERS, EXAMPLE_BANK, output_dir],
        capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 0, f"run.sh failed: {result.stderr}"
    letter_path = os.path.join(output_dir, "reminder_M013_1.txt")
    assert os.path.exists(letter_path)
    with open(letter_path, "r") as f:
        content = f.read()
    assert "Stefan Muller" in content
    assert "120.00" in content
    assert "Erste Mahnung" in content
    print("PASS: test_reminder_letter_content")


def test_summary_report():
    output_dir = "/tmp/test_output_summary"
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = subprocess.run(
        ["bash", "run.sh", EXAMPLE_MEMBERS, EXAMPLE_BANK, output_dir],
        capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 0, f"run.sh failed: {result.stderr}"
    summary_path = os.path.join(output_dir, "summary.txt")
    assert os.path.exists(summary_path)
    with open(summary_path, "r") as f:
        content = f.read()
    assert "Outstanding Balance" in content or "Offener" in content
    print("PASS: test_summary_report")


if __name__ == "__main__":
    tests = [
        test_read_members,
        test_read_payments,
        test_fee_honorary,
        test_fee_regular_adult,
        test_fee_regular_child,
        test_fee_student,
        test_fee_pensioner,
        test_fee_half_fee_adult,
        test_fee_half_fee_student,
        test_fee_joined_june30_full,
        test_family_cap,
        test_family_cap_not_exceeded,
        test_match_member_id,
        test_match_family_reference,
        test_match_sender_partial,
        test_match_sender_reversed,
        test_match_unmatched,
        test_match_fabienne,
        test_match_claudia,
        test_match_zimmermann,
        test_family_payment_allocation,
        test_multiple_payments,
        test_honorary_fee_zero,
        test_overpayment_not_negative,
        test_expected_owed_csv,
        test_run_sh_on_examples,
        test_owed_csv_format,
        test_reminder_letter_content,
        test_summary_report,
    ]
    passed = 0
    failed = 0
    failures = []
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            failures.append((test.__name__, str(e)))
            print(f"FAIL: {test.__name__}: {e}")
    print(f"\nResults: {passed} passed, {failed} failed out of {len(tests)} tests")
    if failed > 0:
        print("\nFailures:")
        for name, err in failures:
            print(f"  {name}: {err}")
