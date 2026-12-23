import csv
import json
import os
import subprocess
import sys
import tempfile

def run_scenario(scenario):
    """Run a scenario and compare output with expected."""
    name = scenario["name"]
    members_csv = scenario["members_csv"]
    bank_csv = scenario["bank_csv"]
    expected_owed = scenario["expected_owed"]
    
    # Create temp directory
    with tempfile.TemporaryDirectory() as tmpdir:
        # Write members.csv
        members_path = os.path.join(tmpdir, "members.csv")
        with open(members_path, "w", newline="", encoding="utf-8") as f:
            f.write(members_csv)
        
        # Write bank.csv
        bank_path = os.path.join(tmpdir, "bank.csv")
        with open(bank_path, "w", newline="", encoding="utf-8") as f:
            f.write(bank_csv)
        
        # Run the program
        output_dir = os.path.join(tmpdir, "output")
        result = subprocess.run(
            ["bash", "run.sh", members_path, bank_path, output_dir],
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            return False, f"run.sh failed with exit code {result.returncode}: {result.stderr[:200]}"
        
        # Read output
        owed_path = os.path.join(output_dir, "owed.csv")
        if not os.path.exists(owed_path):
            return False, "owed.csv not found"
        
        # Parse output
        got = {}
        with open(owed_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                got[row["member_id"]] = float(row["amount"])
        
        # Parse expected
        exp = {}
        for item in expected_owed:
            exp[item["member_id"]] = float(item["amount"])
        
        # Compare
        all_keys = set(list(got.keys()) + list(exp.keys()))
        for mid in all_keys:
            g = got.get(mid, 0.0)
            e = exp.get(mid, 0.0)
            if abs(g - e) > 0.005:
                return False, f"{mid}: expected {e:.2f}, got {g:.2f}"
        
        return True, "PASS"

def main():
    # Load scenarios
    scenarios_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scenarios.json")
    with open(scenarios_path, encoding="utf-8") as f:
        scenarios = json.load(f)
    
    passed = 0
    failed = 0
    
    for scenario in scenarios:
        name = scenario["name"]
        ok, msg = run_scenario(scenario)
        if ok:
            passed += 1
            print(f"PASS: {name}")
        else:
            failed += 1
            print(f"FAIL: {name} - {msg}")
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)

if __name__ == "__main__":
    main()
