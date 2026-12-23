"""Acceptance test for scenario: family_cap_full_payment - family cap 260, full family payment."""
import csv
import os
import subprocess
import tempfile
import shutil

def run_test():
    members_csv = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Parent One,1980-01-01,"Street 1, 12345 City",parent1@example.com,2015-01-01,F01,regular
M002,Parent Two,1982-02-02,"Street 1, 12345 City",parent2@example.com,2015-01-01,F01,regular
M003,Child One,2010-03-03,"Street 1, 12345 City",child1@example.com,2015-01-01,F01,regular
M004,Child Two,2015-04-04,"Street 1, 12345 City",child2@example.com,2015-01-01,F01,regular"""

    bank_csv = """date,amount,sender,reference
2026-05-01,260.00,Parent One,Familie Test"""

    expected_owed = {
        "M001": 0.0,
        "M002": 0.0,
        "M003": 0.0,
        "M004": 0.0,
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

        # Family cap is 260, family paid 260, so all members should be fully paid
        assert len(got) == 0, f"Expected no members in owed.csv (family fully paid), got {got}"

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_family_cap_full_payment():
    """End-to-end test for family_cap_full_payment scenario."""
    run_test()


if __name__ == "__main__":
    test_family_cap_full_payment()
    print("PASS: family_cap_full_payment")
