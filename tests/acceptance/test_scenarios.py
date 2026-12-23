#!/usr/bin/env python3
"""End-to-end acceptance tests for every scenario in scenarios.json."""
import csv
import io
import os
import subprocess
import sys
import tempfile
import json

TEST_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(TEST_DIR)
sys.path.insert(0, PROJECT_ROOT)


def load_scenarios():
    scenarios_path = os.path.join(PROJECT_ROOT, "scenarios.json")
    with open(scenarios_path, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_owed_csv(text):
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
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def run_program(members_csv, bank_csv, output_dir):
    result = subprocess.run(
        ["bash", "run.sh", members_csv, bank_csv, output_dir],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=120
    )
    return result


def _create_scenario_test(scenario):
    """Create a test function for a scenario."""
    scenario_name = scenario["name"]
    covers = ", ".join(scenario.get("covers", []))

    def test_func():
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

        print(f"PASS: test_{scenario_name}")

    test_func.__name__ = f"test_{scenario_name}"
    test_func.__doc__ = f"Test scenario {scenario_name}. Covers: {covers}"
    return test_func


# Dynamically create a test function for every scenario in scenarios.json
_scenarios = load_scenarios()
for _scenario in _scenarios:
    _func = _create_scenario_test(_scenario)
    globals()[_func.__name__] = _func

del _scenarios, _scenario, _func

if __name__ == "__main__":
    for name in sorted(globals()):
        if name.startswith("test_"):
            globals()[name]()
    print("All scenario tests passed!")
