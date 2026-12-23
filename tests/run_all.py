#!/usr/bin/env python3
"""Run all tests for the club fee calculator."""

import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

# Add repo root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def parse_owed(text):
    """Parse owed.csv content into a dict."""
    rows = {}
    rd = csv.reader(text.splitlines())
    head = [h.strip().lower() for h in next(rd, [])]
    if head != ["member_id", "amount"]:
        return None, f"owed.csv header must be exactly member_id,amount, found {head}"
    for r in rd:
        if not r or not "".join(r).strip():
            continue
        try:
            rows[r[0].strip()] = float(r[1])
        except Exception:
            return None, f"line cannot be read: {r}"
    return rows, None


def compare_owed(expected_text, got_text):
    """Compare two owed.csv contents."""
    exp, err = parse_owed(expected_text)
    if err:
        return False, f"Expected parse error: {err}"
    got, err = parse_owed(got_text)
    if err:
        return False, f"Got parse error: {err}"
    
    all_keys = sorted(set(list(exp.keys()) + list(got.keys())))
    for key in all_keys:
        e = exp.get(key, 0.0)
        g = got.get(key, 0.0)
        if abs(e - g) > 0.01:
            return False, f"{key}: expected {e:.2f}, got {g:.2f}"
    return True, ""


def run_scenario(scenario, scenario_idx):
    """Run a single scenario as an end-to-end test."""
    name = scenario["name"]
    members_csv = scenario["members_csv"]
    bank_csv = scenario["bank_csv"]
    expected_owed = scenario["expected_owed"]
    
    tmpdir = tempfile.mkdtemp(prefix=f"test_{scenario_idx}_")
    try:
        members_file = os.path.join(tmpdir, "members.csv")
        bank_file = os.path.join(tmpdir, "bank.csv")
        output_dir = os.path.join(tmpdir, "output")
        
        with open(members_file, 'w', encoding='utf-8') as f:
            f.write(members_csv)
        with open(bank_file, 'w', encoding='utf-8') as f:
            f.write(bank_csv)
        
        result = subprocess.run(
            ["bash", "run.sh", members_file, bank_file, output_dir],
            capture_output=True, text=True, timeout=30
        )
        
        if result.returncode != 0:
            return False, f"run.sh exited with code {result.returncode}: {result.stderr[:200]}"
        
        owed_file = os.path.join(output_dir, "owed.csv")
        if not os.path.exists(owed_file):
            return False, "owed.csv not created"
        
        with open(owed_file, encoding='utf-8') as f:
            got_text = f.read()
        
        expected_lines = ["member_id,amount"]
        for item in sorted(expected_owed, key=lambda x: x["member_id"]):
            expected_lines.append(f"{item['member_id']},{item['amount']:.2f}")
        expected_text = "\n".join(expected_lines) + "\n"
        
        match, msg = compare_owed(expected_text, got_text)
        if not match:
            return False, f"Output mismatch: {msg}"
        
        return True, ""
    
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_unit():
    """Run unit tests for individual functions."""
    tests_passed = 0
    tests_failed = 0
    results = []
    
    from club_fee import compute_fee, name_match
    
    # Test adult regular
    m = {"birth_date": "1980-05-15", "joined": "2020-01-01", "status": "regular"}
    if compute_fee(m) == 120:
        tests_passed += 1
        results.append("PASS: adult regular fee = 120")
    else:
        tests_failed += 1
        results.append(f"FAIL: adult regular fee = {compute_fee(m)}, expected 120")
    
    # Test child regular
    m = {"birth_date": "2015-05-15", "joined": "2020-01-01", "status": "regular"}
    if compute_fee(m) == 60:
        tests_passed += 1
        results.append("PASS: child regular fee = 60")
    else:
        tests_failed += 1
        results.append(f"FAIL: child regular fee = {compute_fee(m)}, expected 60")
    
    # Test student
    m = {"birth_date": "2000-05-15", "joined": "2020-01-01", "status": "student"}
    if compute_fee(m) == 80:
        tests_passed += 1
        results.append("PASS: student fee = 80")
    else:
        tests_failed += 1
        results.append(f"FAIL: student fee = {compute_fee(m)}, expected 80")
    
    # Test pensioner
    m = {"birth_date": "1940-05-15", "joined": "2020-01-01", "status": "pensioner"}
    if compute_fee(m) == 80:
        tests_passed += 1
        results.append("PASS: pensioner fee = 80")
    else:
        tests_failed += 1
        results.append(f"FAIL: pensioner fee = {compute_fee(m)}, expected 80")
    
    # Test honorary
    m = {"birth_date": "1940-05-15", "joined": "2020-01-01", "status": "honorary"}
    if compute_fee(m) == 0:
        tests_passed += 1
        results.append("PASS: honorary fee = 0")
    else:
        tests_failed += 1
        results.append(f"FAIL: honorary fee = {compute_fee(m)}, expected 0")
    
    # Test half-year rule for adult
    m = {"birth_date": "1980-05-15", "joined": "2026-07-01", "status": "regular"}
    if compute_fee(m) == 60:
        tests_passed += 1
        results.append("PASS: adult half-year fee = 60")
    else:
        tests_failed += 1
        results.append(f"FAIL: adult half-year fee = {compute_fee(m)}, expected 60")
    
    # Test half-year rule for student
    m = {"birth_date": "2000-05-15", "joined": "2026-07-01", "status": "student"}
    if compute_fee(m) == 40:
        tests_passed += 1
        results.append("PASS: student half-year fee = 40")
    else:
        tests_failed += 1
        results.append(f"FAIL: student half-year fee = {compute_fee(m)}, expected 40")
    
    # Test half-year boundary
    m = {"birth_date": "1980-05-15", "joined": "2026-06-30", "status": "regular"}
    if compute_fee(m) == 120:
        tests_passed += 1
        results.append("PASS: adult joining June 30 = 120")
    else:
        tests_failed += 1
        results.append(f"FAIL: adult joining June 30 = {compute_fee(m)}, expected 120")
    
    m = {"birth_date": "1980-05-15", "joined": "2026-07-01", "status": "regular"}
    if compute_fee(m) == 60:
        tests_passed += 1
        results.append("PASS: adult joining July 1 = 60")
    else:
        tests_failed += 1
        results.append(f"FAIL: adult joining July 1 = {compute_fee(m)}, expected 60")
    
    return tests_passed, tests_failed, results


def main():
    total_passed = 0
    total_failed = 0
    
    with open("scenarios.json", encoding="utf-8") as f:
        scenarios = json.load(f)
    
    print("=== Unit Tests ===")
    up, uf, ur = test_unit()
    total_passed += up
    total_failed += uf
    for r in ur:
        print(r)
    
    print(f"\n=== Scenario Tests ({len(scenarios)} scenarios) ===")
    for idx, scenario in enumerate(scenarios):
        name = scenario["name"]
        passed, msg = run_scenario(scenario, idx)
        if passed:
            total_passed += 1
            print(f"PASS: {name}")
        else:
            total_failed += 1
            print(f"FAIL: {name} - {msg}")
    
    print(f"\nRESULT passed={total_passed} failed={total_failed}")
    
    if total_failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
