#!/usr/bin/env python3
import subprocess
import os
import sys
import tempfile
import csv

def run_test(name, test_func):
    try:
        test_func()
        print(f"PASS: {name}")
        return True, 0
    except Exception as e:
        print(f"FAIL: {name} - {e}")
        return False, str(e)

def test_run_sh_exists():
    assert os.path.exists("run.sh"), "run.sh does not exist"

def test_main_py_exists():
    assert os.path.exists("main.py"), "main.py does not exist"

def test_examples_exist():
    assert os.path.exists("examples/members.csv"), "members.csv does not exist"
    assert os.path.exists("examples/bank.csv"), "bank.csv does not exist"

def test_run_sh_runs_successfully():
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0, f"run.sh failed: {result.stderr}"

def test_owed_csv_exists():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert os.path.exists(os.path.join(tmpdir, "owed.csv")), "owed.csv not created"

def test_owed_csv_has_correct_header():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.reader(f)
            header = next(reader)
            assert header == ["member_id", "amount"], f"Wrong header: {header}"

def test_honorary_members_not_in_owed():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M008" not in owed_ids, "Honorary member M008 should not owe money"
            assert "M023" not in owed_ids, "Honorary member M023 should not owe money"

def test_pensioner_sandra_meier_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M006" not in owed_ids, "Sandra Meier (M006) should be fully paid"

def test_m005_fully_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M005" not in owed_ids, "M005 should be fully paid"

def test_m007_fully_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M007" not in owed_ids, "M007 should be fully paid"

def test_m011_fully_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M011" not in owed_ids, "M011 should be fully paid"

def test_m012_fully_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M012" not in owed_ids, "M012 should be fully paid"

def test_m014_fully_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M014" not in owed_ids, "M014 should be fully paid"

def test_m015_fully_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M015" not in owed_ids, "M015 should be fully paid"

def test_m018_fully_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M018" not in owed_ids, "M018 should be fully paid"

def test_m019_fully_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M019" not in owed_ids, "M019 should be fully paid"

def test_m024_fully_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            owed_ids = [row["member_id"] for row in reader]
            assert "M024" not in owed_ids, "M024 should be fully paid"

def test_family_huber_correct():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        with open(os.path.join(tmpdir, "owed.csv")) as f:
            reader = csv.DictReader(f)
            rows = {row["member_id"]: float(row["amount"]) for row in reader}
        assert abs(rows.get("M001", -1) - 86.67) < 0.02, f"M001 should owe ~86.67, got {rows.get('M001')}"
        assert abs(rows.get("M002", -1) - 86.67) < 0.02, f"M002 should owe ~86.67, got {rows.get('M002')}"
        assert abs(rows.get("M003", -1) - 43.33) < 0.02, f"M003 should owe ~43.33, got {rows.get('M003')}"
        assert abs(rows.get("M004", -1) - 43.33) < 0.02, f"M004 should owe ~43.33, got {rows.get('M004')}"

def test_summary_exists():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert os.path.exists(os.path.join(tmpdir, "summary.txt")), "summary.txt not created"

def test_reminder_letters_exist():
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True, timeout=30
        )
        owed_files = [f for f in os.listdir(tmpdir) if f.startswith("reminder_") and f.endswith(".txt")]
        assert len(owed_files) > 0, "No reminder letters created"

def main():
    tests = [
        ("run_sh_exists", test_run_sh_exists),
        ("main_py_exists", test_main_py_exists),
        ("examples_exist", test_examples_exist),
        ("run_sh_runs_successfully", test_run_sh_runs_successfully),
        ("owed_csv_exists", test_owed_csv_exists),
        ("owed_csv_has_correct_header", test_owed_csv_has_correct_header),
        ("honorary_members_not_in_owed", test_honorary_members_not_in_owed),
        ("pensioner_sandra_meier_paid", test_pensioner_sandra_meier_paid),
        ("m005_fully_paid", test_m005_fully_paid),
        ("m007_fully_paid", test_m007_fully_paid),
        ("m011_fully_paid", test_m011_fully_paid),
        ("m012_fully_paid", test_m012_fully_paid),
        ("m014_fully_paid", test_m014_fully_paid),
        ("m015_fully_paid", test_m015_fully_paid),
        ("m018_fully_paid", test_m018_fully_paid),
        ("m019_fully_paid", test_m019_fully_paid),
        ("m024_fully_paid", test_m024_fully_paid),
        ("family_huber_correct", test_family_huber_correct),
        ("summary_exists", test_summary_exists),
        ("reminder_letters_exist", test_reminder_letters_exist),
    ]
    
    passed = 0
    failed = 0
    for name, test_func in tests:
        result, err = run_test(name, test_func)
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\nRESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)

if __name__ == "__main__":
    main()
