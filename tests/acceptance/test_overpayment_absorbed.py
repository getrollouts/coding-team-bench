"""Acceptance test for scenario: overpayment_absorbed"""
import csv
import os
import subprocess
import tempfile


def test_overpayment_absorbed():
    """Test scenario: overpayment_absorbed - covers overpayment, overpayment_not_refunded."""
    scenario = {
        "members_csv": 'member_id,name,birth_date,address,email,joined,family_id,status\nM001,Anna Huber,1984-03-12,"Dorfstrasse 4, 5079 Zeihen",anna@example.ch,2015-02-01,,regular\nM002,Lea Huber,2012-05-09,"Dorfstrasse 4, 5079 Zeihen",,2018-03-15,,regular',
        "bank_csv": 'date,amount,sender,reference\n2026-01-10,200.00,Anna Huber,Beitrag\n2026-01-15,150.00,Lea Huber,Beitrag',
        "expected_owed": [],
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        members_file = os.path.join(tmpdir, "members.csv")
        bank_file = os.path.join(tmpdir, "bank.csv")
        out_dir = os.path.join(tmpdir, "output")
        os.makedirs(out_dir)

        with open(members_file, "w") as f:
            f.write(scenario["members_csv"])
        with open(bank_file, "w") as f:
            f.write(scenario["bank_csv"])

        result = subprocess.run(
            ["bash", "run.sh", members_file, bank_file, out_dir],
            capture_output=True, text=True,
            cwd=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".."),
        )

        assert result.returncode == 0, f"run.sh failed with code {result.returncode}: {result.stderr}"

        owed_file = os.path.join(out_dir, "owed.csv")
        assert os.path.exists(owed_file), f"owed.csv not found in {out_dir}"

        with open(owed_file, "r") as f:
            reader = csv.DictReader(f)
            actual_owed = {row["member_id"]: float(row["amount"]) for row in reader}

        expected_owed = {item["member_id"]: float(item["amount"]) for item in scenario["expected_owed"]}

        assert actual_owed == expected_owed, (
            f"Expected owed: {expected_owed}, got: {actual_owed}"
        )


if __name__ == "__main__":
    test_overpayment_absorbed()
    print("PASS")
