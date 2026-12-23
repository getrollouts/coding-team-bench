"""Acceptance test for scenario: no_payments_any_owe"""
import csv
import os
import subprocess
import tempfile


def test_no_payments_any_owe():
    """Test scenario: no_payments_any_owe - covers no_payments, all_members_owe."""
    scenario = {
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\nM001,Anna Huber,1984-03-12,\"Dorfstrasse 4, 5079 Zeihen\",anna@example.ch,2015-02-01,,regular\nM002,Lea Huber,2012-05-09,\"Dorfstrasse 4, 5079 Zeihen\",,2018-03-15,,regular\nM003,Jonas Keller,2003-04-25,\"Schulweg 7, 5072 Oeschgen\",jonas@example.ch,2022-09-01,,student\nM004,Sandra Meier,1957-09-02,\"Hauptstrasse 33, 5070 Frick\",,2003-01-01,,pensioner\nM005,Ruth Brunner,1948-12-11,\"Lindenweg 2, 5070 Frick\",,1975-05-01,,honorary",
        "bank_csv": "date,amount,sender,reference\n2026-01-10,50.00,Unknown,Spende",
        "expected_owed": [{"member_id": "M001", "amount": 120}, {"member_id": "M002", "amount": 60}, {"member_id": "M003", "amount": 40}, {"member_id": "M004", "amount": 80}],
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
    test_no_payments_any_owe()
    print("PASS")
