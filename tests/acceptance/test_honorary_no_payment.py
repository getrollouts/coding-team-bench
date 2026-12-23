"""Acceptance test for scenario: honorary_no_payment - honorary members pay 0."""
import csv
import os
import subprocess
import tempfile
import shutil

def run_test():
    members_csv = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Alice Müller,1980-05-15,"Mainz 1, 55116 Mainz",alice@example.com,2020-01-01,,honorary
M002,Bob Schmidt,1985-06-20,"Berlin 2, 10115 Berlin",bob@example.com,2021-03-01,,regular"""

    bank_csv = """date,amount,sender,reference
2026-05-01,120.00,Bob Schmidt,Beitrag 2026"""

    expected_owed = {
        "M001": 0.0,
        "M002": 0.0,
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

        # Honorary members pay 0, so owed.csv should be empty (no members with amount > 0)
        # Since both M001 and M002 have amount 0.0, owed.csv should have no rows
        assert len(got) == 0, f"Expected no members in owed.csv (all paid), got {got}"

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_honorary_no_payment():
    """End-to-end test for honorary_no_payment scenario."""
    run_test()


if __name__ == "__main__":
    test_honorary_no_payment()
    print("PASS: honorary_no_payment")
