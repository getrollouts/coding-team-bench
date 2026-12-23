import subprocess
import json
import os
import csv
import tempfile
import shutil
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def run_scenario(scenario):
    """Run a scenario and compare output."""
    name = scenario["name"]
    members_csv = scenario["members_csv"]
    bank_csv = scenario["bank_csv"]
    expected = scenario["expected_owed"]
    
    tmpdir = tempfile.mkdtemp()
    try:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        out_dir = os.path.join(tmpdir, "output")
        
        with open(members_path, "w") as f:
            f.write(members_csv)
        with open(bank_path, "w") as f:
            f.write(bank_csv)
        
        result = subprocess.run(
            ["bash", "run.sh", members_path, bank_path, out_dir],
            capture_output=True, text=True, timeout=30
        )
        
        if result.returncode != 0:
            return f"FAIL: run.sh exited with code {result.returncode}: {result.stderr[:200]}"
        
        # Read actual output
        actual = []
        owed_path = os.path.join(out_dir, "owed.csv")
        if os.path.exists(owed_path):
            with open(owed_path, "r") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    actual.append({"member_id": row["member_id"], "amount": float(row["amount"])})
        
        # Compare
        expected_sorted = sorted(expected, key=lambda x: x["member_id"])
        actual_sorted = sorted(actual, key=lambda x: x["member_id"])
        
        if len(expected_sorted) != len(actual_sorted):
            return f"FAIL: expected {len(expected_sorted)} members, got {len(actual_sorted)}"
        
        for exp, act in zip(expected_sorted, actual_sorted):
            if exp["member_id"] != act["member_id"]:
                return f"FAIL: member_id mismatch: expected {exp["member_id"]}, got {act["member_id"]}"
            if abs(exp["amount"] - act["amount"]) > 0.01:
                return f"FAIL: {exp["member_id"]} amount mismatch: expected {exp["amount"]}, got {act["amount"]}"
        
        return "PASS"
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_process():
    """Unit test for process function."""
    from club_fees import process, parse_members, parse_bank, calc_fee, calc_age
    
    # Test honoraries pay 0
    members = [{
        "member_id": "M001", "name": "Test", "birth_date": "1980-01-01",
        "address": "", "email": "", "joined": "2020-01-01",
        "family_id": None, "status": "honorary"
    }]
    owed, _ = process(members, [])
    assert owed["M001"] == 0.0, f"Honorary should owe 0, got {owed["M001"]}"
    
    # Test adult fee
    members = [{
        "member_id": "M001", "name": "Test", "birth_date": "1980-01-01",
        "address": "", "email": "", "joined": "2020-01-01",
        "family_id": None, "status": "regular"
    }]
    owed, _ = process(members, [])
    assert owed["M001"] == 120.0, f"Adult should owe 120, got {owed["M001"]}"
    
    # Test child fee
    members = [{
        "member_id": "M001", "name": "Test", "birth_date": "2015-01-01",
        "address": "", "email": "", "joined": "2020-01-01",
        "family_id": None, "status": "regular"
    }]
    owed, _ = process(members, [])
    assert owed["M001"] == 60.0, f"Child should owe 60, got {owed["M001"]}"
    
    # Test student fee
    members = [{
        "member_id": "M001", "name": "Test", "birth_date": "2000-01-01",
        "address": "", "email": "", "joined": "2020-01-01",
        "family_id": None, "status": "student"
    }]
    owed, _ = process(members, [])
    assert owed["M001"] == 80.0, f"Student should owe 80, got {owed["M001"]}"
    
    # Test pensioner fee
    members = [{
        "member_id": "M001", "name": "Test", "birth_date": "1945-01-01",
        "address": "", "email": "", "joined": "2020-01-01",
        "family_id": None, "status": "pensioner"
    }]
    owed, _ = process(members, [])
    assert owed["M001"] == 80.0, f"Pensioner should owe 80, got {owed["M001"]}"
    
    # Test late joining (half fee)
    members = [{
        "member_id": "M001", "name": "Test", "birth_date": "1980-01-01",
        "address": "", "email": "", "joined": "2026-07-15",
        "family_id": None, "status": "regular"
    }]
    owed, _ = process(members, [])
    assert owed["M001"] == 60.0, f"Late joining adult should owe 60, got {owed["M001"]}"
    
    # Test joining on June 30 (NOT late)
    members = [{
        "member_id": "M001", "name": "Test", "birth_date": "1980-01-01",
        "address": "", "email": "", "joined": "2026-06-30",
        "family_id": None, "status": "regular"
    }]
    owed, _ = process(members, [])
    assert owed["M001"] == 120.0, f"June 30 joining should owe 120, got {owed["M001"]}"
    
    print("Unit tests passed")


if __name__ == "__main__":
    with open("scenarios.json") as f:
        scenarios = json.load(f)
    
    total_pass = 0
    total_fail = 0
    
    for scenario in scenarios:
        result = run_scenario(scenario)
        status = "PASS" if result == "PASS" else "FAIL"
        print(f"  {scenario["name"]}: {status}")
        if result == "PASS":
            total_pass += 1
        else:
            total_fail += 1
            print(f"    {result}")
    
    # Run unit tests
    try:
        test_process()
        total_pass += 1
    except Exception as e:
        print(f"  unit_tests: FAIL: {e}")
        total_fail += 1
    
    print(f"RESULT passed={total_pass} failed={total_fail}")
    if total_fail > 0:
        exit(1)
