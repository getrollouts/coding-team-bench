"""Acceptance test for scenario: student_full_payment - students pay 80, can pay in parts."""
import csv
import os
import subprocess
import tempfile
import shutil

def run_test():
    members_csv = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Student Test,2000-03-15,"Street 1, 12345 City",student@example.com,2020-01-01,,student"""

    bank_csv = """date,amount,sender,reference
2026-04-01,40.00,Student Test,Beitrag Teil 1
2026-05-01,40.00,Student Test,Beitrag Teil 2"""

    expected_owed = {
        "M001": 0.0,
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

        # Student fee is 80, paid 80, so owed should be 0, not in owed.csv
        assert len(got) == 0, f"Expected no members in owed.csv (fully paid), got {got}"

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_student_full_payment():
    """End-to-end test for student_full_payment scenario."""
    run_test()


if __name__ == "__main__":
    test_student_full_payment()
    print("PASS: student_full_payment")
