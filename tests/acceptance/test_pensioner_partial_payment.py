"""Acceptance test for scenario: pensioner_partial_payment - pensioners pay 80."""
import csv
import os
import subprocess
import tempfile
import shutil

def run_test():
    members_csv = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Pensioner Test,1950-05-15,"Street 1, 12345 City",pensioner@example.com,2010-01-01,,pensioner"""

    bank_csv = """date,amount,sender,reference
2026-06-01,40.00,Pensioner Test,Beitrag Teil 1"""

    expected_owed = {
        "M001": 40.0,
    }

    tmpdir = tempfile.mkdtemp()
    try:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        out_dir = os.path.join(tmpdir, "output")
        os.makedirs(out_dir)

        with open(members_path, "w", encoding="utf-8") as f:
            f.write(members_csv)
        with open(bank_path, "w", encoding="utf-8") as f:
            f.write(bank_csv)

        result = subprocess.run(
            ["bash", "run.sh", members_path, bank_path, out_dir],
            capture_output=True, text=True, timeout=120
        )

        assert result.returncode == 0, f"run.sh failed with exit code {result.returncode}: {result.stderr}"

        owed_path = os.path.join(out_dir, "owed.csv")
        assert os.path.exists(owed_path), "owed.csv was not created"

        with open(owed_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            got = {}
            for row in reader:
                got[row["member_id"]] = float(row["amount"])

        all_keys = set(list(expected_owed.keys()) + list(got.keys()))
        for key in all_keys:
            exp_val = expected_owed.get(key, 0.0)
            got_val = got.get(key, 0.0)
            assert abs(exp_val - got_val) < 0.005, f"{key}: expected {exp_val:.2f}, got {got_val:.2f}"

        for key in got:
            assert key in expected_owed, f"Unexpected member {key} in output"

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_pensioner_partial_payment():
    """End-to-end test for pensioner_partial_payment scenario."""
    run_test()


if __name__ == "__main__":
    test_pensioner_partial_payment()
    print("PASS: pensioner_partial_payment")
