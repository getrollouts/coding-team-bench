"""End-to-end acceptance tests for each scenario in scenarios.json.

For EVERY scenario in scenarios.json, this module provides one test that:
1. Writes members_csv and bank_csv to a temporary directory
2. Runs `bash run.sh <members> <bank> <tmp_out>`
3. Compares <tmp_out>/owed.csv with expected_owed (member_id and amount, amounts compared to 2 decimals)
"""
import csv
import io
import os
import subprocess
import sys
import tempfile
import json

# Ensure kasse package is importable
# The test file is at tests/acceptance/test_scenarios.py
# Project root is at tests/../.. = one level up from tests/
TEST_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(TEST_DIR)
sys.path.insert(0, PROJECT_ROOT)


def load_scenarios():
    """Load scenarios from scenarios.json."""
    scenarios_path = os.path.join(PROJECT_ROOT, "scenarios.json")
    with open(scenarios_path, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_owed_csv(text):
    """Parse an owed.csv file and return a dict of member_id -> amount."""
    rows = {}
    rd = csv.reader(io.StringIO(text))
    head = [h.strip().lower() for h in next(rd, [])]
    if head != ["member_id", "amount"]:
        raise ValueError(f"owed.csv header must be exactly member_id,amount, found {head}")
    for r in rd:
        if not r or not "".join(r).strip():
            continue
        rows[r[0].strip()] = float(r[1])
    return rows


def write_csv(content, path):
    """Write content to a file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def run_program(members_csv, bank_csv, output_dir):
    """Run bash run.sh with the given inputs and return the result."""
    result = subprocess.run(
        ["bash", "run.sh", members_csv, bank_csv, output_dir],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=120
    )
    return result


def test_ds11_full_club():
    """Test scenario ds11_full_club.
    Covers: adults, children, students, pensioners, honorary, family cap,
    split payments, family payments, misspelled names, unassignable payments,
    overpayments, half fee for late joiners.
    """
    scenario = None
    for s in load_scenarios():
        if s["name"] == "ds11_full_club":
            scenario = s
            break
    assert scenario is not None, "Scenario ds11_full_club not found in scenarios.json"

    with tempfile.TemporaryDirectory() as tmpdir:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        out_dir = os.path.join(tmpdir, "output")
        os.makedirs(out_dir, exist_ok=True)

        write_csv(scenario["members_csv"], members_path)
        write_csv(scenario["bank_csv"], bank_path)

        result = run_program(members_path, bank_path, out_dir)
        assert result.returncode == 0, f"run.sh failed: {result.stderr}"

        owed_path = os.path.join(out_dir, "owed.csv")
        assert os.path.exists(owed_path), "owed.csv was not created"

        owed_content = open(owed_path, encoding="utf-8").read()
        got_owed = parse_owed_csv(owed_content)

        expected_owed = {e["member_id"]: e["amount"] for e in scenario["expected_owed"]}

        # Check that all expected members are present with correct amounts
        all_keys = set(list(got_owed.keys()) + list(expected_owed.keys()))
        for member_id in all_keys:
            expected_amount = expected_owed.get(member_id, 0.0)
            got_amount = got_owed.get(member_id, 0.0)
            assert abs(got_amount - expected_amount) < 0.01, \
                f"Member {member_id}: expected {expected_amount:.2f}, got {got_amount:.2f}"

    print("PASS: test_ds11_full_club")


def test_ds22_large_club():
    """Test scenario ds22_large_club.
    Covers: adults, children, students, pensioners, honorary, family cap,
    split payments, family payments, misspelled names, unassignable payments,
    overpayments, half fee for late joiners, reversed name order.
    """
    scenario = None
    for s in load_scenarios():
        if s["name"] == "ds22_large_club":
            scenario = s
            break
    assert scenario is not None, "Scenario ds22_large_club not found in scenarios.json"

    with tempfile.TemporaryDirectory() as tmpdir:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        out_dir = os.path.join(tmpdir, "output")
        os.makedirs(out_dir, exist_ok=True)

        write_csv(scenario["members_csv"], members_path)
        write_csv(scenario["bank_csv"], bank_path)

        result = run_program(members_path, bank_path, out_dir)
        assert result.returncode == 0, f"run.sh failed: {result.stderr}"

        owed_path = os.path.join(out_dir, "owed.csv")
        assert os.path.exists(owed_path), "owed.csv was not created"

        owed_content = open(owed_path, encoding="utf-8").read()
        got_owed = parse_owed_csv(owed_content)

        expected_owed = {e["member_id"]: e["amount"] for e in scenario["expected_owed"]}

        all_keys = set(list(got_owed.keys()) + list(expected_owed.keys()))
        for member_id in all_keys:
            expected_amount = expected_owed.get(member_id, 0.0)
            got_amount = got_owed.get(member_id, 0.0)
            assert abs(got_amount - expected_amount) < 0.01, \
                f"Member {member_id}: expected {expected_amount:.2f}, got {got_amount:.2f}"

    print("PASS: test_ds22_large_club")


def test_ds33_mixed():
    """Test scenario ds33_mixed.
    Covers: adults, children, students, pensioners, honorary, family cap,
    split payments, family payments, unassignable payments, overpayments,
    half fee for late joiners.
    """
    scenario = None
    for s in load_scenarios():
        if s["name"] == "ds33_mixed":
            scenario = s
            break
    assert scenario is not None, "Scenario ds33_mixed not found in scenarios.json"

    with tempfile.TemporaryDirectory() as tmpdir:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        out_dir = os.path.join(tmpdir, "output")
        os.makedirs(out_dir, exist_ok=True)

        write_csv(scenario["members_csv"], members_path)
        write_csv(scenario["bank_csv"], bank_path)

        result = run_program(members_path, bank_path, out_dir)
        assert result.returncode == 0, f"run.sh failed: {result.stderr}"

        owed_path = os.path.join(out_dir, "owed.csv")
        assert os.path.exists(owed_path), "owed.csv was not created"

        owed_content = open(owed_path, encoding="utf-8").read()
        got_owed = parse_owed_csv(owed_content)

        expected_owed = {e["member_id"]: e["amount"] for e in scenario["expected_owed"]}

        all_keys = set(list(got_owed.keys()) + list(expected_owed.keys()))
        for member_id in all_keys:
            expected_amount = expected_owed.get(member_id, 0.0)
            got_amount = got_owed.get(member_id, 0.0)
            assert abs(got_amount - expected_amount) < 0.01, \
                f"Member {member_id}: expected {expected_amount:.2f}, got {got_amount:.2f}"

    print("PASS: test_ds33_mixed")


if __name__ == "__main__":
    test_ds11_full_club()
    test_ds22_large_club()
    test_ds33_mixed()
    print("\nAll scenario tests passed!")
