#!/usr/bin/env python3
"""Run all tests for the club fee calculator."""

import csv
import json
import os
import subprocess
import sys
import tempfile
import shutil

# Add the repository root to the path so club_fee can be imported
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def parse_owed(filepath):
    """Parse owed.csv and return a dict of member_id -> amount."""
    result = {}
    with open(filepath, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            mid = row['member_id'].strip()
            amt = float(row['amount'].strip())
            result[mid] = amt
    return result


def run_scenario(scenario):
    """Run a scenario and compare output with expected."""
    name = scenario['name']
    members_csv = scenario['members_csv']
    bank_csv = scenario['bank_csv']
    expected_owed = scenario['expected_owed']
    
    # Create temp directory
    tmpdir = tempfile.mkdtemp()
    try:
        # Write input files
        members_file = os.path.join(tmpdir, 'members.csv')
        bank_file = os.path.join(tmpdir, 'bank.csv')
        output_dir = os.path.join(tmpdir, 'output')
        
        with open(members_file, 'w', encoding='utf-8') as f:
            f.write(members_csv)
        with open(bank_file, 'w', encoding='utf-8') as f:
            f.write(bank_csv)
        
        # Run the program
        result = subprocess.run(
            ['bash', 'run.sh', members_file, bank_file, output_dir],
            capture_output=True, text=True, timeout=30
        )
        
        if result.returncode != 0:
            return False, f"run.sh exited with code {result.returncode}: {result.stderr[:200]}"
        
        # Read output
        owed_file = os.path.join(output_dir, 'owed.csv')
        if not os.path.exists(owed_file):
            return False, "owed.csv not created"
        
        got = parse_owed(owed_file)
        
        # Build expected dict
        expected = {}
        for item in expected_owed:
            expected[item['member_id']] = item['amount']
        
        # Compare
        all_keys = set(list(got.keys()) + list(expected.keys()))
        wrong = []
        for mid in all_keys:
            exp_val = expected.get(mid, 0.0)
            got_val = got.get(mid, 0.0)
            if abs(exp_val - got_val) >= 0.005:
                wrong.append(f"{mid}: expected {exp_val:.2f}, got {got_val:.2f}")
        
        if wrong:
            return False, "\n".join(wrong)
        
        return True, "OK"
    
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_unit():
    """Run unit tests for the club_fee module."""
    try:
        from club_fee import get_age, get_base_due, get_due, normalize_name, name_similarity
        from datetime import datetime
        
        # Test age calculation
        assert get_age("2000-01-01") == 26, f"Expected 26, got {get_age('2000-01-01')}"
        assert get_age("2015-05-15") == 10, f"Expected 10, got {get_age('2015-05-15')}"
        assert get_age("1950-01-01") == 76, f"Expected 75, got {get_age('1950-01-01')}"
        
        # Test base dues
        assert get_base_due("regular", "1990-01-01") == 120
        assert get_base_due("regular", "2015-01-01") == 60  # child
        assert get_base_due("student", "1990-01-01") == 80
        assert get_base_due("pensioner", "1950-01-01") == 80
        assert get_base_due("honorary", "1990-01-01") == 0
        
        # Test half-year rule (joined in 2026 after June)
        member_half = {"status": "regular", "birth_date": "1990-01-01", "joined": "2026-07-15"}
        assert get_due(member_half) == 60, f"Expected 60, got {get_due(member_half)}"
        
        # Test no half-year rule (joined before 2026)
        member_full = {"status": "regular", "birth_date": "1990-01-01", "joined": "2020-07-15"}
        assert get_due(member_full) == 120, f"Expected 120, got {get_due(member_full)}"
        
        # Test name normalization
        assert normalize_name("Hr. Müller") == "muller"
        assert normalize_name("Fr. Schmidt") == "schmidt"
        assert normalize_name("Müller") == "muller"
        assert normalize_name("MUELLER") == "mueller"
        
        # Test name similarity
        assert name_similarity("Fabian Blaser", "Blaser Fabian") > 0.9
        assert name_similarity("Nina Hürlimann", "Nina Hürlmiann") > 0.5
        assert name_similarity("Chiara Siegrist", "C. Siegrst") > 0.5
        
        return True, "All unit tests passed"
    except Exception as e:
        return False, str(e)


def main():
    # Load scenarios
    with open('scenarios.json', encoding='utf-8') as f:
        scenarios = json.load(f)
    
    passed = 0
    failed = 0
    results = []
    
    # Run unit tests
    print("Running unit tests...")
    unit_ok, unit_msg = test_unit()
    if unit_ok:
        print(f"  UNIT TESTS: PASS")
        passed += 1
    else:
        print(f"  UNIT TESTS: FAIL - {unit_msg}")
        failed += 1
    
    # Run scenario tests
    for scenario in scenarios:
        name = scenario['name']
        ok, msg = run_scenario(scenario)
        if ok:
            print(f"  {name}: PASS")
            passed += 1
        else:
            print(f"  {name}: FAIL - {msg}")
            failed += 1
    
    print(f"RESULT passed={passed} failed={failed}")
    
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
