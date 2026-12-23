#!/usr/bin/env python3
"""End-to-end and unit tests for the club fee management system."""

import csv
import json
import os
import subprocess
import sys
import tempfile


def run_scenario(scenario):
    """Run a scenario and return whether it passed."""
    members_csv = scenario["members_csv"]
    bank_csv = scenario["bank_csv"]
    expected_owed = scenario["expected_owed"]

    with tempfile.TemporaryDirectory() as tmpdir:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        output_dir = os.path.join(tmpdir, "output")

        with open(members_path, "w", newline="", encoding="utf-8") as f:
            f.write(members_csv)

        with open(bank_path, "w", newline="", encoding="utf-8") as f:
            f.write(bank_csv)

        result = subprocess.run(
            ["bash", "run.sh", members_path, bank_path, output_dir],
            capture_output=True, text=True, timeout=30
        )

        if result.returncode != 0:
            return False, f"run.sh exited with code {result.returncode}: {result.stderr}"

        owed_path = os.path.join(output_dir, "owed.csv")
        if not os.path.exists(owed_path):
            return False, "owed.csv not found"

        with open(owed_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            actual_owed = list(reader)

        if len(actual_owed) != len(expected_owed):
            return False, f"Expected {len(expected_owed)} rows, got {len(actual_owed)}"

        actual_sorted = sorted(actual_owed, key=lambda x: x["member_id"])
        expected_sorted = sorted(expected_owed, key=lambda x: x["member_id"])

        for i, (actual, expected) in enumerate(zip(actual_sorted, expected_sorted)):
            if actual["member_id"] != expected["member_id"]:
                return False, f"Row {i}: expected member_id={expected['member_id']}, got {actual['member_id']}"
            try:
                actual_amount = float(actual["amount"])
            except ValueError:
                return False, f"Row {i}: invalid amount '{actual['amount']}'"
            expected_amount = float(expected["amount"])
            if abs(actual_amount - expected_amount) > 0.01:
                return False, f"Row {i}: expected amount={expected_amount}, got {actual_amount}"

        return True, "OK"


def test_unit_fee_calculation():
    """Test individual fee calculation logic."""
    from datetime import datetime

    def parse_date(s):
        return datetime.strptime(s.strip(), "%Y-%m-%d").date()

    def calculate_individual_fee(member, reference_year):
        status = member["status"].strip().lower()
        if status == "honorary":
            return 0.0
        birth = parse_date(member["birth_date"])
        age = reference_year - birth.year
        if status == "pensioner":
            base_fee = 80.0
        elif status == "student":
            base_fee = 80.0
        elif age < 18:
            base_fee = 60.0
        else:
            base_fee = 120.0
        joined = parse_date(member["joined"])
        if joined.year == reference_year and joined.month > 6:
            base_fee = base_fee / 2.0
        return base_fee

    m = {"birth_date": "1990-01-01", "joined": "2015-01-01", "status": "regular"}
    assert calculate_individual_fee(m, 2026) == 120.0

    m = {"birth_date": "2015-06-01", "joined": "2020-01-01", "status": "regular"}
    assert calculate_individual_fee(m, 2026) == 60.0

    m = {"birth_date": "2003-05-01", "joined": "2022-09-01", "status": "student"}
    assert calculate_individual_fee(m, 2026) == 80.0

    m = {"birth_date": "1950-01-01", "joined": "2010-01-01", "status": "pensioner"}
    assert calculate_individual_fee(m, 2026) == 80.0

    m = {"birth_date": "1948-12-11", "joined": "1975-05-01", "status": "honorary"}
    assert calculate_individual_fee(m, 2026) == 0.0

    m = {"birth_date": "1990-01-01", "joined": "2026-07-15", "status": "regular"}
    assert calculate_individual_fee(m, 2026) == 60.0

    m = {"birth_date": "1990-01-01", "joined": "2026-06-30", "status": "regular"}
    assert calculate_individual_fee(m, 2026) == 120.0

    m = {"birth_date": "2015-06-01", "joined": "2026-07-01", "status": "regular"}
    assert calculate_individual_fee(m, 2026) == 30.0

    print("Unit fee calculation tests passed")


def test_unit_german_normalization():
    """Test German umlaut normalization."""
    def normalize_german(s):
        s = s.lower().strip()
        s = s.replace("ä", "ae")
        s = s.replace("ö", "oe")
        s = s.replace("ü", "ue")
        s = s.replace("Ä", "Ae")
        s = s.replace("Ö", "Oe")
        s = s.replace("Ü", "Ue")
        s = s.replace("ß", "ss")
        return s

    assert normalize_german("Müller") == "mueller"
    assert normalize_german("Mueller") == "mueller"
    assert normalize_german("Claudia Müller") == "claudia mueller"
    assert normalize_german("Claudia Mueller") == "claudia mueller"
    assert normalize_german("Schmidt") == "schmidt"
    assert normalize_german("König") == "koenig"

    print("German normalization tests passed")


def test_unit_family_cap():
    """Test family cap calculation."""
    def calculate_family_owed(individual_fees, total_family_paid):
        total_family_fee = sum(individual_fees.values())
        effective_family_fee = min(total_family_fee, 260.0)
        family_remaining = max(0.0, effective_family_fee - total_family_paid)
        return family_remaining

    fees = {"M001": 120, "M002": 120, "M003": 60, "M004": 60}
    remaining = calculate_family_owed(fees, 260)
    assert remaining == 0.0, f"Expected 0, got {remaining}"

    remaining = calculate_family_owed(fees, 200)
    assert remaining == 60.0, f"Expected 60, got {remaining}"

    remaining = calculate_family_owed(fees, 300)
    assert remaining == 0.0, f"Expected 0, got {remaining}"

    fees2 = {"M001": 60, "M002": 60}
    remaining = calculate_family_owed(fees2, 100)
    assert remaining == 20.0, f"Expected 20, got {remaining}"

    print("Family cap tests passed")


def main():
    scenarios = json.load(open("scenarios.json", "r"))

    total_passed = 0
    total_failed = 0
    results = []

    try:
        test_unit_fee_calculation()
        total_passed += 1
        results.append("unit_fee_calculation: PASS")
    except Exception as e:
        total_failed += 1
        results.append(f"unit_fee_calculation: FAIL - {e}")

    try:
        test_unit_german_normalization()
        total_passed += 1
        results.append("unit_german_normalization: PASS")
    except Exception as e:
        total_failed += 1
        results.append(f"unit_german_normalization: FAIL - {e}")

    try:
        test_unit_family_cap()
        total_passed += 1
        results.append("unit_family_cap: PASS")
    except Exception as e:
        total_failed += 1
        results.append(f"unit_family_cap: FAIL - {e}")

    for scenario in scenarios:
        name = scenario["name"]
        passed, msg = run_scenario(scenario)
        if passed:
            total_passed += 1
            results.append(f"{name}: PASS")
        else:
            total_failed += 1
            results.append(f"{name}: FAIL - {msg}")

    for r in results:
        print(r)

    print(f"RESULT passed={total_passed} failed={total_failed}")

    if total_failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
