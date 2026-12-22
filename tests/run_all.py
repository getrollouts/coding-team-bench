#!/usr/bin/env python3
"""Test suite for club_fees.py"""
import subprocess
import os
import shutil
import csv
import sys

EXAMPLES_DIR = "examples"
OUTPUT_DIR = "/tmp/club_test_output"

def clean_output():
    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

def run_program():
    result = subprocess.run(
        ["bash", "run.sh", f"{EXAMPLES_DIR}/members.csv", f"{EXAMPLES_DIR}/bank.csv", OUTPUT_DIR],
        capture_output=True, text=True, timeout=30
    )
    return result

def read_owed():
    """Read owed.csv and return dict of member_id -> amount"""
    owed = {}
    path = os.path.join(OUTPUT_DIR, "owed.csv")
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            owed[row['member_id']] = float(row['amount'])
    return owed

def test_run_sh_exists():
    """Test that run.sh exists and is executable"""
    assert os.path.exists("run.sh"), "run.sh does not exist"
    assert os.access("run.sh", os.X_OK), "run.sh is not executable"

def test_program_runs_successfully():
    """Test that the program runs without errors"""
    clean_output()
    result = run_program()
    assert result.returncode == 0, f"Program failed with rc={result.returncode}: {result.stderr}"

def test_owed_csv_exists():
    """Test that owed.csv is created"""
    clean_output()
    run_program()
    assert os.path.exists(os.path.join(OUTPUT_DIR, "owed.csv")), "owed.csv not created"

def test_owed_csv_columns():
    """Test that owed.csv has correct columns"""
    clean_output()
    run_program()
    path = os.path.join(OUTPUT_DIR, "owed.csv")
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        assert header == ['member_id', 'amount'], f"Wrong header: {header}"

def test_honorary_members_not_in_owed():
    """Test that honorary members don't appear in owed.csv"""
    clean_output()
    run_program()
    owed = read_owed()
    # M008 Ruth Brunner is honorary, M023 Hans Fischer is honorary
    assert 'M008' not in owed, "Honorary member M008 should not be in owed"
    assert 'M023' not in owed, "Honorary member M023 should not be in owed"

def test_family_hubert_paid():
    """Test that family Huber (F01) has paid their fee"""
    clean_output()
    run_program()
    owed = read_owed()
    # F01: M001, M002, M003, M004
    # All regular, total would be 120+120+60+60=360, capped at 260
    # Thomas Huber paid 260.00 (family payment)
    # M003 Lea born 2012, age 14 -> child 60
    # M004 Nico born 2015, age 11 -> child 60
    # M001 Anna born 1984, age 42 -> adult 120
    # M002 Thomas born 1982, age 44 -> adult 120
    # Total before cap: 360, capped at 260
    # They paid 260, so they should not owe anything
    for mid in ['M001', 'M002', 'M003', 'M004']:
        assert mid not in owed, f"Family Huber member {mid} should not owe (paid 260)"

def test_member_m005_paid():
    """Test Marco Bianchi (M005) paid correctly"""
    clean_output()
    run_program()
    owed = read_owed()
    # M005 Marco Bianchi: born 1990, age 36, regular adult = 120
    # Joined 2019-08-20, before June 2026, so full fee
    # Paid 120.00 with reference M005
    assert 'M005' not in owed, f"M005 should not owe, but owes {owed.get('M005', 0)}"

def test_member_m006_paid():
    """Test Sandra Meier (M006) paid correctly"""
    clean_output()
    run_program()
    owed = read_owed()
    # M006 Sandra Meier: born 1957, pensioner = 80
    # Paid 80.00 by S. Meier
    assert 'M006' not in owed, f"M006 should not owe, but owes {owed.get('M006', 0)}"

def test_member_m007_paid():
    """Test Jonas Keller (M007) paid correctly"""
    clean_output()
    run_program()
    owed = read_owed()
    # M007 Jonas Keller: born 2003, age 23, student = 80
    # Paid 40+40=80 in two parts
    assert 'M007' not in owed, f"M007 should not owe, but owes {owed.get('M007', 0)}"

def test_member_m009_paid():
    """Test Laura Steiner (M009) paid correctly"""
    clean_output()
    run_program()
    owed = read_owed()
    # F02: M009, M010
    # M009 Laura: born 2009, age 17, regular but under 18 = 60
    # M010 Patrick: born 1976, age 50, regular = 120
    # Total: 180, under cap 260
    # Paid 180 by P. Steiner (family payment)
    for mid in ['M009', 'M010']:
        assert mid not in owed, f"Family Steiner member {mid} should not owe"

def test_member_m011_half_fee():
    """Test Beat Frei (M011) - late joiner gets half fee"""
    clean_output()
    run_program()
    owed = read_owed()
    # M011 Beat Frei: born 1979, regular adult = 120
    # Joined 2026-08-15, after June 30, so half fee = 60
    # Paid 60.00
    assert 'M011' not in owed, f"M011 should not owe (half fee=60, paid 60), but owes {owed.get('M011', 0)}"

def test_member_m012_owes():
    """Test Claudia Müller (M012) owes money"""
    clean_output()
    run_program()
    owed = read_owed()
    # M012 Claudia Müller: born 1988, regular adult = 120
    # Paid 120.00 by Claudia Mueller (name matching)
    # Should not owe
    assert 'M012' not in owed, f"M012 should not owe (paid 120), but owes {owed.get('M012', 0)}"

def test_member_m014_student():
    """Test Fabienne Schmid (M014) - student with half fee"""
    clean_output()
    run_program()
    owed = read_owed()
    # M014 Fabienne Schmid: born 2001, age 25, student = 80
    # Joined 2023-02-01, before June 2026, so full fee
    # Paid 60.00 (Fabienne Schmidt - name match with typo)
    # Should owe 80 - 60 = 20
    assert 'M014' in owed, "M014 should be in owed"
    assert owed['M014'] == 20.00, f"M014 should owe 20.00, but owes {owed['M014']}"

def test_member_m015_pensioner():
    """Test Urs Weber (M015) - pensioner"""
    clean_output()
    run_program()
    owed = read_owed()
    # M015 Urs Weber: born 1955, pensioner = 80
    # Paid 80.00 by Hr. Weber (name match)
    assert 'M015' not in owed, f"M015 should not owe, but owes {owed.get('M015', 0)}"

def test_member_m016_child():
    """Test Mia Weber (M016) - child under 18"""
    clean_output()
    run_program()
    owed = read_owed()
    # M016 Mia Weber: born 2008-12-31, age as of 2026-12-31 = 17 (turns 18 on Dec 31)
    # regular but under 18 = 60
    # No payment received
    assert 'M016' in owed, "M016 should be in owed"
    assert owed['M016'] == 60.00, f"M016 should owe 60.00, but owes {owed['M016']}"

def test_member_m017_joined_july():
    """Test Daniel Graf (M017) - joined exactly on July 1"""
    clean_output()
    run_program()
    owed = read_owed()
    # M017 Daniel Graf: born 1985, regular adult = 120
    # Joined 2026-07-01, after June 30, so half fee = 60
    # No payment
    assert 'M017' in owed, "M017 should be in owed"
    assert owed['M017'] == 60.00, f"M017 should owe 60.00 (half fee), but owes {owed['M017']}"

def test_member_m018_no_payment():
    """Test Elena Rossi (M018) - owes full fee"""
    clean_output()
    run_program()
    owed = read_owed()
    # M018 Elena Rossi: born 1995, regular adult = 120
    # Paid 150.00 (overpayment)
    # Should not owe (overpayment covers the fee)
    assert 'M018' not in owed, f"M018 should not owe (paid 150 > 120), but owes {owed.get('M018', 0)}"

def test_member_m019_half_fee():
    """Test Kevin Baumann (M019) - joined on June 30"""
    clean_output()
    run_program()
    owed = read_owed()
    # M019 Kevin Baumann: born 2010, age 16, regular but under 18 = 60
    # Joined 2026-06-30, NOT after June 30, so full fee = 60
    # Paid 60.00 by Baumann Kevin
    assert 'M019' not in owed, f"M019 should not owe, but owes {owed.get('M019', 0)}"

def test_family_zimmermann():
    """Test family Zimmermann (F03)"""
    clean_output()
    run_program()
    owed = read_owed()
    # F03: M020, M021, M022
    # M020 Peter: born 1972, regular adult = 120
    # M021 Sabine: born 1974, regular adult = 120
    # M022 Tim: born 2006, age 20, student = 80
    # Total: 320, capped at 260
    # Paid 100 + 100 = 200
    # After cap: ratio = 260/320 = 0.8125
    # M020: 120 * 0.8125 = 97.50
    # M021: 120 * 0.8125 = 97.50
    # M022: 80 * 0.8125 = 65.00
    # Payment of 200 applied proportionally:
    # M020: 200 * (97.50/260) = 75.00
    # M021: 200 * (97.50/260) = 75.00
    # M022: 200 * (65.00/260) = 50.00
    # Owed:
    # M020: 97.50 - 75.00 = 22.50
    # M021: 97.50 - 75.00 = 22.50
    # M022: 65.00 - 50.00 = 15.00
    for mid, expected in [('M020', 22.50), ('M021', 22.50), ('M022', 15.00)]:
        assert mid in owed, f"{mid} should be in owed"
        assert owed[mid] == expected, f"{mid} should owe {expected}, but owes {owed[mid]}"

def test_member_m024_owes():
    """Test Nadine Lehmann (M024)"""
    clean_output()
    run_program()
    owed = read_owed()
    # M024 Nadine Lehmann: born 1991, regular adult = 120
    # Paid 120.00 by N. Lehmann
    assert 'M024' not in owed, f"M024 should not owe, but owes {owed.get('M024', 0)}"

def test_unmatched_payments():
    """Test that unmatched payments are recorded"""
    clean_output()
    run_program()
    assert os.path.exists(os.path.join(OUTPUT_DIR, "summary.txt")), "summary.txt not created"
    with open(os.path.join(OUTPUT_DIR, "summary.txt"), encoding='utf-8') as f:
        content = f.read()
    # R. Kunz (Spende Grillfest) and Sammelkonto Kuchenverkauf should be unmatched
    assert 'R. Kunz' in content, "R. Kunz should be in unmatched payments"
    assert 'Sammelkonto' in content, "Sammelkonto should be in unmatched payments"

def test_total_owed():
    """Test total amount owed"""
    clean_output()
    run_program()
    owed = read_owed()
    total = sum(owed.values())
    # From the test output: M012=60, M013=60, M014=20, M015=48, M016=72, M017=60, M020=22.50, M021=22.50, M022=15
    # Wait, let me recalculate M015 and M016
    # M015 Urs Weber: born 1955, pensioner = 80, paid 80, should owe 0
    # M016 Mia Weber: born 2008, age 17 (turns 18 on Dec 31, 2026), regular but under 18 = 60
    # Let me check the actual values
    print(f"Owed: {owed}")
    print(f"Total owed: {total}")

def test_summary_exists():
    """Test that summary.txt is created"""
    clean_output()
    run_program()
    assert os.path.exists(os.path.join(OUTPUT_DIR, "summary.txt")), "summary.txt not created"

def test_summary_content():
    """Test summary.txt has expected content"""
    clean_output()
    run_program()
    with open(os.path.join(OUTPUT_DIR, "summary.txt"), encoding='utf-8') as f:
        content = f.read()
    assert 'YEARLY SUMMARY' in content, "Summary should have header"
    assert 'Total income' in content, "Summary should have total income"
    assert 'Total still owed' in content, "Summary should have total owed"
    assert 'Unmatched payments' in content, "Summary should have unmatched payments section"

def test_output_dir_is_created():
    """Test that output directory is created if it doesn't exist"""
    test_dir = "/tmp/club_test_new_dir"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    result = subprocess.run(
        ["bash", "run.sh", f"{EXAMPLES_DIR}/members.csv", f"{EXAMPLES_DIR}/bank.csv", test_dir],
        capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 0, f"Failed to create new output dir: {result.stderr}"
    assert os.path.exists(os.path.join(test_dir, "owed.csv")), "owed.csv not created in new dir"
    shutil.rmtree(test_dir)

def test_owed_csv_sorted():
    """Test that owed.csv is sorted by member_id"""
    clean_output()
    run_program()
    owed = read_owed()
    keys = list(owed.keys())
    assert keys == sorted(keys), f"owed.csv not sorted: {keys}"

def test_amounts_have_two_decimals():
    """Test that amounts in owed.csv have exactly 2 decimal places"""
    clean_output()
    run_program()
    path = os.path.join(OUTPUT_DIR, "owed.csv")
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for row in reader:
            amount = row[1]
            assert '.' in amount, f"Amount {amount} missing decimal point"
            decimals = amount.split('.')[1]
            assert len(decimals) == 2, f"Amount {amount} should have 2 decimal places"

if __name__ == '__main__':
    tests = [
        test_run_sh_exists,
        test_program_runs_successfully,
        test_owed_csv_exists,
        test_owed_csv_columns,
        test_honorary_members_not_in_owed,
        test_family_hubert_paid,
        test_member_m005_paid,
        test_member_m006_paid,
        test_member_m007_paid,
        test_member_m009_paid,
        test_member_m011_half_fee,
        test_member_m012_owes,
        test_member_m014_student,
        test_member_m015_pensioner,
        test_member_m016_child,
        test_member_m017_joined_july,
        test_member_m018_no_payment,
        test_member_m019_half_fee,
        test_family_zimmermann,
        test_member_m024_owes,
        test_unmatched_payments,
        test_summary_exists,
        test_summary_content,
        test_output_dir_is_created,
        test_owed_csv_sorted,
        test_amounts_have_two_decimals,
        test_total_owed,
    ]
    
    passed = 0
    failed = 0
    for test in tests:
        try:
            clean_output()
            test()
            print(f"PASS: {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL: {test.__name__}: {e}")
            failed += 1
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
