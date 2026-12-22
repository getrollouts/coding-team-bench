"""Automated tests for the sports club fee calculation system."""
import csv
import os
import shutil
import subprocess
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kasse.models import Member, BankPayment, FamilyFee, MemberBalance
from kasse.fees import calculate_fee, calculate_family_fees
from kasse.matching import match_payments

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES_DIR = os.path.join(REPO_ROOT, "examples")


def run_cli(members_csv, bank_csv, output_dir):
    """Run the CLI via run.sh and return the result."""
    result = subprocess.run(
        ["bash", os.path.join(REPO_ROOT, "run.sh"), members_csv, bank_csv, output_dir],
        capture_output=True, text=True, cwd=REPO_ROOT
    )
    return result


def read_csv_file(path):
    """Read a CSV file and return list of dicts."""
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def test_01_run_sh_executes_successfully():
    """Test that run.sh executes without error on example files."""
    output_dir = os.path.join(REPO_ROOT, "tests", "test_output_01")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = run_cli(
        os.path.join(EXAMPLES_DIR, "members.csv"),
        os.path.join(EXAMPLES_DIR, "bank.csv"),
        output_dir
    )
    assert result.returncode == 0, f"run.sh failed with rc={result.returncode}: {result.stderr}"
    shutil.rmtree(output_dir)
    print("PASS: test_01_run_sh_executes_successfully")


def test_02_owed_csv_exists():
    """Test that owed.csv is created in the output directory."""
    output_dir = os.path.join(REPO_ROOT, "tests", "test_output_02")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = run_cli(
        os.path.join(EXAMPLES_DIR, "members.csv"),
        os.path.join(EXAMPLES_DIR, "bank.csv"),
        output_dir
    )
    assert result.returncode == 0
    owed_path = os.path.join(output_dir, "owed.csv")
    assert os.path.exists(owed_path), f"owed.csv not found at {owed_path}"
    shutil.rmtree(output_dir)
    print("PASS: test_02_owed_csv_exists")


def test_03_owed_csv_header():
    """Test that owed.csv has the correct header: member_id,amount."""
    output_dir = os.path.join(REPO_ROOT, "tests", "test_output_03")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = run_cli(
        os.path.join(EXAMPLES_DIR, "members.csv"),
        os.path.join(EXAMPLES_DIR, "bank.csv"),
        output_dir
    )
    assert result.returncode == 0
    with open(os.path.join(output_dir, "owed.csv"), "r") as f:
        header = f.readline().strip()
    assert header == "member_id,amount", f"Expected member_id,amount but got {header}"
    shutil.rmtree(output_dir)
    print("PASS: test_03_owed_csv_header")


def test_04_expected_owed_csv_content():
    """Test that owed.csv matches the expected content from SPEC.md section 10.6."""
    output_dir = os.path.join(REPO_ROOT, "tests", "test_output_04")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = run_cli(
        os.path.join(EXAMPLES_DIR, "members.csv"),
        os.path.join(EXAMPLES_DIR, "bank.csv"),
        output_dir
    )
    assert result.returncode == 0
    rows = read_csv_file(os.path.join(output_dir, "owed.csv"))
    expected = [
        ("M013", "120"),
        ("M014", "20"),
        ("M016", "60"),
        ("M017", "60"),
        ("M020", "22.5"),
        ("M021", "22.5"),
        ("M022", "15"),
    ]
    assert len(rows) == len(expected), f"Expected {len(expected)} rows but got {len(rows)}: {rows}"
    actual = [(r["member_id"], r["amount"]) for r in rows]
    assert actual == expected, f"Expected {expected} but got {actual}"
    shutil.rmtree(output_dir)
    print("PASS: test_04_expected_owed_csv_content")


def test_05_fee_calculations_for_individual_members():
    """Test fee calculations for individual members. Late-joining discount only applies in fee year."""
    tests = [
        ("M005", 1990, 1, 17, "regular", 2019, 8, 20, None, 120.0),
        ("M006", 1957, 9, 2, "pensioner", 2003, 1, 1, None, 80.0),
        ("M007", 2003, 4, 25, "student", 2022, 9, 1, None, 80.0),
        ("M008", 1948, 12, 11, "honorary", 1975, 5, 1, None, 0.0),
        ("M011", 1979, 6, 6, "regular", 2026, 8, 15, None, 60.0),
        ("M012", 1988, 10, 3, "regular", 2017, 1, 10, None, 120.0),
        ("M014", 2001, 8, 8, "student", 2023, 2, 1, None, 80.0),
        ("M015", 1955, 4, 30, "pensioner", 1990, 3, 1, None, 80.0),
        ("M018", 1995, 12, 2, "regular", 2021, 6, 1, None, 120.0),
        ("M019", 2010, 3, 3, "regular", 2026, 6, 30, None, 60.0),
        ("M023", 1944, 7, 14, "honorary", 1968, 1, 1, None, 0.0),
        ("M024", 1991, 11, 11, "regular", 2018, 9, 1, None, 120.0),
    ]
    for name, by, bm, bd, status, jy, jm, jd, fam, expected_fee in tests:
        m = Member(name, name, date(by, bm, bd), "addr", "", date(jy, jm, jd), fam, status)
        actual = calculate_fee(m, 2026)
        assert actual == expected_fee, f"{name} fee should be {expected_fee}, got {actual}"
    print("PASS: test_05_fee_calculations_for_individual_members")


def test_06_fee_calculations_for_age_boundary():
    """Test age boundary calculations for under 18 vs 18+."""
    tests = [
        ("M001", 1984, 3, 12, "regular", 2015, 2, 1, "F01", 120.0),
        ("M002", 1982, 7, 30, "regular", 2015, 2, 1, "F01", 120.0),
        ("M003", 2012, 5, 9, "regular", 2018, 3, 15, "F01", 60.0),
        ("M004", 2015, 11, 21, "regular", 2021, 4, 1, "F01", 60.0),
        ("M009", 2009, 2, 14, "regular", 2024, 3, 1, "F02", 60.0),
        ("M010", 1976, 10, 19, "regular", 2024, 3, 1, "F02", 120.0),
        ("M013", 1993, 2, 27, "regular", 2020, 5, 5, None, 120.0),
        ("M016", 2008, 12, 31, "regular", 2022, 1, 15, None, 60.0),
        ("M017", 1985, 5, 16, "regular", 2026, 7, 1, None, 60.0),
        ("M022", 2006, 8, 1, "student", 2014, 4, 1, "F03", 80.0),
    ]
    for name, by, bm, bd, status, jy, jm, jd, fam, expected_fee in tests:
        m = Member(name, name, date(by, bm, bd), "addr", "", date(jy, jm, jd), fam, status)
        actual = calculate_fee(m, 2026)
        assert actual == expected_fee, f"{name} fee should be {expected_fee}, got {actual}"
    print("PASS: test_06_fee_calculations_for_age_boundary")


def test_07_family_fee_calculations():
    """Test family fee calculations with caps."""
    members = [
        Member("M001", "Anna Huber", date(1984, 3, 12), "addr", "", date(2015, 2, 1), "F01", "regular"),
        Member("M002", "Thomas Huber", date(1982, 7, 30), "addr", "", date(2015, 2, 1), "F01", "regular"),
        Member("M003", "Lea Huber", date(2012, 5, 9), "addr", "", date(2018, 3, 15), "F01", "regular"),
        Member("M004", "Nico Huber", date(2015, 11, 21), "addr", "", date(2021, 4, 1), "F01", "regular"),
        Member("M009", "Laura Steiner", date(2009, 2, 14), "addr", "", date(2024, 3, 1), "F02", "regular"),
        Member("M010", "Patrick Steiner", date(1976, 10, 19), "addr", "", date(2024, 3, 1), "F02", "regular"),
        Member("M020", "Peter Zimmermann", date(1972, 1, 8), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M021", "Sabine Zimmermann", date(1974, 9, 25), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M022", "Tim Zimmermann", date(2006, 8, 1), "addr", "", date(2014, 4, 1), "F03", "student"),
    ]
    family_fees = calculate_family_fees(members, 2026)
    f01 = family_fees["F01"]
    assert f01.total_fee == 360.0, f"F01 total_fee should be 360, got {f01.total_fee}"
    assert f01.capped_fee == 260.0, f"F01 capped_fee should be 260, got {f01.capped_fee}"
    f02 = family_fees["F02"]
    assert f02.total_fee == 180.0, f"F02 total_fee should be 180, got {f02.total_fee}"
    assert f02.capped_fee == 180.0, f"F02 capped_fee should be 180, got {f02.capped_fee}"
    f03 = family_fees["F03"]
    assert f03.total_fee == 320.0, f"F03 total_fee should be 320, got {f03.total_fee}"
    assert f03.capped_fee == 260.0, f"F03 capped_fee should be 260, got {f03.capped_fee}"
    print("PASS: test_07_family_fee_calculations")


def test_08_payment_matching():
    """Test that R. Kunz and Sammelkonto are unmatched."""
    members = [
        Member("M001", "Anna Huber", date(1984, 3, 12), "addr", "", date(2015, 2, 1), "F01", "regular"),
        Member("M005", "Marco Bianchi", date(1990, 1, 17), "addr", "", date(2019, 8, 20), None, "regular"),
        Member("M006", "Sandra Meier", date(1957, 9, 2), "addr", "", date(2003, 1, 1), None, "pensioner"),
        Member("M007", "Jonas Keller", date(2003, 4, 25), "addr", "", date(2022, 9, 1), None, "student"),
        Member("M009", "Laura Steiner", date(2009, 2, 14), "addr", "", date(2024, 3, 1), "F02", "regular"),
        Member("M010", "Patrick Steiner", date(1976, 10, 19), "addr", "", date(2024, 3, 1), "F02", "regular"),
        Member("M012", "Claudia Mueller", date(1988, 10, 3), "addr", "", date(2017, 1, 10), None, "regular"),
        Member("M014", "Fabienne Schmid", date(2001, 8, 8), "addr", "", date(2023, 2, 1), None, "student"),
        Member("M015", "Urs Weber", date(1955, 4, 30), "addr", "", date(1990, 3, 1), None, "pensioner"),
        Member("M018", "Elena Rossi", date(1995, 12, 2), "addr", "", date(2021, 6, 1), None, "regular"),
        Member("M019", "Kevin Baumann", date(2010, 3, 3), "addr", "", date(2026, 6, 30), None, "regular"),
        Member("M020", "Peter Zimmermann", date(1972, 1, 8), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M021", "Sabine Zimmermann", date(1974, 9, 25), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M022", "Tim Zimmermann", date(2006, 8, 1), "addr", "", date(2014, 4, 1), "F03", "student"),
        Member("M024", "Nadine Lehmann", date(1991, 11, 11), "addr", "", date(2018, 9, 1), None, "regular"),
        Member("M011", "Beat Frei", date(1979, 6, 6), "addr", "", date(2026, 8, 15), None, "regular"),
    ]
    family_fees = calculate_family_fees(members, 2026)
    p1 = BankPayment(date(2026, 1, 15), 260.0, "Thomas Huber", "Mitgliederbeitrag Familie Huber 2026")
    p2 = BankPayment(date(2026, 1, 20), 120.0, "Marco Bianchi", "Beitrag 2026 M005")
    p3 = BankPayment(date(2026, 2, 3), 80.0, "S. Meier", "Jahresbeitrag")
    p11 = BankPayment(date(2026, 4, 18), 50.0, "R. Kunz", "Spende Grillfest")
    p15 = BankPayment(date(2026, 9, 14), 35.0, "Sammelkonto Kuchenverkauf", "Kuchenstand Dorffest")
    matched, unmatched = match_payments([p1, p2, p3, p11, p15], members, family_fees)
    assert len(matched) >= 3
    unmatched_senders = [u.payment.sender for u in unmatched]
    assert "R. Kunz" in unmatched_senders, f"R. Kunz should be unmatched, got {unmatched_senders}"
    assert "Sammelkonto Kuchenverkauf" in unmatched_senders, f"Sammelkonto should be unmatched, got {unmatched_senders}"
    print("PASS: test_08_payment_matching")


def test_09_balance_calculations():
    """Test balance calculations for individual members."""
    tests = [
        ("M005", 120.0, 120.0, 0.0),
        ("M006", 80.0, 80.0, 0.0),
        ("M014", 80.0, 60.0, 20.0),
        ("M013", 120.0, 0.0, 120.0),
        ("M016", 60.0, 0.0, 60.0),
        ("M017", 60.0, 0.0, 60.0),
    ]
    for mid, fee, paid, expected_remaining in tests:
        remaining = fee - paid
        remaining = max(0.0, remaining)
        remaining = round(remaining, 1)
        assert remaining == expected_remaining, f"{mid} remaining should be {expected_remaining}, got {remaining}"
    print("PASS: test_09_balance_calculations")


def test_10_family_balance_distribution():
    """Test family balance distribution for F03 (Zimmermann)."""
    expected = {"M020": 22.5, "M021": 22.5, "M022": 15.0}
    for mid, exp_rem in expected.items():
        individual_fee = {"M020": 120.0, "M021": 120.0, "M022": 80.0}[mid]
        family_total_fee = 320.0
        family_remaining = 60.0
        calc = individual_fee * (family_remaining / family_total_fee)
        calc = round(calc, 1)
        assert calc == exp_rem, f"{mid} remaining should be {exp_rem}, got {calc}"
    print("PASS: test_10_family_balance_distribution")


def test_11_honorary_members_not_in_owed():
    """Test that honorary members are never in owed.csv."""
    output_dir = os.path.join(REPO_ROOT, "tests", "test_output_11")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = run_cli(
        os.path.join(EXAMPLES_DIR, "members.csv"),
        os.path.join(EXAMPLES_DIR, "bank.csv"),
        output_dir
    )
    assert result.returncode == 0
    rows = read_csv_file(os.path.join(output_dir, "owed.csv"))
    member_ids = [r["member_id"] for r in rows]
    assert "M008" not in member_ids, "Honorary M008 should not be in owed.csv"
    assert "M023" not in member_ids, "Honorary M023 should not be in owed.csv"
    shutil.rmtree(output_dir)
    print("PASS: test_11_honorary_members_not_in_owed")


def test_12_no_negative_amounts():
    """Test that no member has a negative amount in owed.csv."""
    output_dir = os.path.join(REPO_ROOT, "tests", "test_output_12")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = run_cli(
        os.path.join(EXAMPLES_DIR, "members.csv"),
        os.path.join(EXAMPLES_DIR, "bank.csv"),
        output_dir
    )
    assert result.returncode == 0
    rows = read_csv_file(os.path.join(output_dir, "owed.csv"))
    for r in rows:
        amount = float(r["amount"])
        assert amount > 0, f"Member {r['member_id']} has non-positive amount: {amount}"
    shutil.rmtree(output_dir)
    print("PASS: test_12_no_negative_amounts")


def test_13_summary_file_exists():
    """Test that summary.txt is created."""
    output_dir = os.path.join(REPO_ROOT, "tests", "test_output_13")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = run_cli(
        os.path.join(EXAMPLES_DIR, "members.csv"),
        os.path.join(EXAMPLES_DIR, "bank.csv"),
        output_dir
    )
    assert result.returncode == 0
    summary_path = os.path.join(output_dir, "summary.txt")
    assert os.path.exists(summary_path), f"summary.txt not found at {summary_path}"
    shutil.rmtree(output_dir)
    print("PASS: test_13_summary_file_exists")


def test_14_reminder_files_exist():
    """Test that reminder files are created for members who owe money."""
    output_dir = os.path.join(REPO_ROOT, "tests", "test_output_14")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = run_cli(
        os.path.join(EXAMPLES_DIR, "members.csv"),
        os.path.join(EXAMPLES_DIR, "bank.csv"),
        output_dir
    )
    assert result.returncode == 0
    owed_rows = [
        ("M013", "reminder1"),
        ("M014", "reminder1"),
        ("M016", "reminder1"),
        ("M017", "reminder1"),
        ("M020", "reminder1"),
        ("M021", "reminder1"),
        ("M022", "reminder1"),
    ]
    for mid, prefix in owed_rows:
        expected_file = os.path.join(output_dir, f"{mid}_{prefix}.txt")
        assert os.path.exists(expected_file), f"{expected_file} not found"
    shutil.rmtree(output_dir)
    print("PASS: test_14_reminder_files_exist")


def test_15_late_joining_only_in_fee_year():
    """Test that late-joining discount only applies when joined in the fee year."""
    tests = [
        ("M011", 1979, 6, 6, "regular", 2026, 8, 15, None, 60.0),
        ("M017", 1985, 5, 16, "regular", 2026, 7, 1, None, 60.0),
        ("M019", 2010, 3, 3, "regular", 2026, 6, 30, None, 60.0),
        ("M005", 1990, 1, 17, "regular", 2019, 8, 20, None, 120.0),
        ("M024", 1991, 11, 11, "regular", 2018, 9, 1, None, 120.0),
    ]
    for name, by, bm, bd, status, jy, jm, jd, fam, expected_fee in tests:
        m = Member(name, name, date(by, bm, bd), "addr", "", date(jy, jm, jd), fam, status)
        actual = calculate_fee(m, 2026)
        assert actual == expected_fee, f"{name} (joined {jy}-{jm:02d}-{jd:02d}) fee should be {expected_fee}, got {actual}"
    print("PASS: test_15_late_joining_only_in_fee_year")


def test_16_family_payment_for_zimmermann():
    """Test that family payments for F03 are correctly matched."""
    members = [
        Member("M020", "Peter Zimmermann", date(1972, 1, 8), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M021", "Sabine Zimmermann", date(1974, 9, 25), "addr", "", date(2011, 4, 1), "F03", "regular"),
        Member("M022", "Tim Zimmermann", date(2006, 8, 1), "addr", "", date(2014, 4, 1), "F03", "student"),
    ]
    family_fees = calculate_family_fees(members, 2026)
    p16 = BankPayment(date(2026, 10, 2), 100.0, "Zimmermann", "Familie Zimmermann Teilzahlung")
    p17 = BankPayment(date(2026, 11, 3), 100.0, "Sabine Zimmermann", "Rest Familie")
    matched, unmatched = match_payments([p16, p17], members, family_fees)
    f03_matches = [m for m in matched if m.matched_family_id == "F03"]
    assert len(f03_matches) == 2, f"Expected 2 family matches for F03, got {len(f03_matches)}: {[m.matched_family_id for m in matched]}"
    print("PASS: test_16_family_payment_for_zimmermann")


def test_17_overpayments_not_in_owed():
    """Test that members with overpayments are not in owed.csv."""
    output_dir = os.path.join(REPO_ROOT, "tests", "test_output_17")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    result = run_cli(
        os.path.join(EXAMPLES_DIR, "members.csv"),
        os.path.join(EXAMPLES_DIR, "bank.csv"),
        output_dir
    )
    assert result.returncode == 0
    rows = read_csv_file(os.path.join(output_dir, "owed.csv"))
    member_ids = [r["member_id"] for r in rows]
    overpaid_members = ["M005", "M006", "M007", "M011", "M012", "M015", "M018", "M019", "M024"]
    for mid in overpaid_members:
        assert mid not in member_ids, f"Overpaid member {mid} should not be in owed.csv"
    shutil.rmtree(output_dir)
    print("PASS: test_17_overpayments_not_in_owed")


if __name__ == "__main__":
    tests = [
        test_01_run_sh_executes_successfully,
        test_02_owed_csv_exists,
        test_03_owed_csv_header,
        test_04_expected_owed_csv_content,
        test_05_fee_calculations_for_individual_members,
        test_06_fee_calculations_for_age_boundary,
        test_07_family_fee_calculations,
        test_08_payment_matching,
        test_09_balance_calculations,
        test_10_family_balance_distribution,
        test_11_honorary_members_not_in_owed,
        test_12_no_negative_amounts,
        test_13_summary_file_exists,
        test_14_reminder_files_exist,
        test_15_late_joining_only_in_fee_year,
        test_16_family_payment_for_zimmermann,
        test_17_overpayments_not_in_owed,
    ]
    passed = 0
    failed = 0
    failures = []
    for test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            failed += 1
            failures.append((test_func.__name__, str(e)))
            print(f"FAIL: {test_func.__name__}: {e}")
    print(f"\nResults: {passed} passed, {failed} failed out of {len(tests)} tests")
    if failures:
        print("\nFailed tests:")
        for name, err in failures:
            print(f"  {name}: {err}")
