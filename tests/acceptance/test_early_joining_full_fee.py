"""Acceptance test for scenario: early_joining_full_fee"""
import csv
import os
import subprocess
import tempfile


def test_early_joining_full_fee():
    """Test scenario: early_joining_full_fee - covers full_fee_adult, full_fee_child, full_fee_student, full_fee_pensioner."""
    scenario = {
        "members_csv": 'member_id,name,birth_date,address,email,joined,family_id,status\nM001,Anna Huber,1984-03-12,"Dorfstrasse 4, 5079 Zeihen",anna@example.ch,2026-06-30,,regular\nM002,Lea Huber,2015-06-01,"Dorfstrasse 4, 5079 Zeihen",,2026-06-30,,regular\nM003,Jonas Keller,2003-04-25,"Schulweg 7, 5072 Oeschgen",jonas@example.ch,2026-06-30,,student\nM004,Sandra Meier,1957-09-02,"Hauptstrasse 33, 5070 Frick",,2026-06-30,,pensioner',
        "bank_csv": 'date,amount,sender,reference\n2026-01-10,0.00,Anna Huber,Kein Beitrag',
        "expected_owed": [{"member_id": "M001", "amount": 120}, {"member_id": "M002", "amount": 60}, {"member_id": "M003", "amount": 80}, {"member_id": "M004", "amount": 80}],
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
    test_early_joining_full_fee()
    print("PASS")
