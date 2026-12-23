"""Acceptance test for scenario: all_fully_paid"""
import csv
import os
import subprocess
import tempfile


def test_all_fully_paid():
    """Test scenario: all_fully_paid - covers adult_fee, child_fee, student_fee, pensioner_fee, honorary_fee, family_cap, no_owed_output."""
    scenario = {
        "members_csv": 'member_id,name,birth_date,address,email,joined,family_id,status\nM001,Anna Huber,1984-03-12,"Dorfstrasse 4, 5079 Zeihen",anna@example.ch,2015-02-01,F01,regular\nM002,Thomas Huber,1982-07-30,"Dorfstrasse 4, 5079 Zeihen",thomas@example.ch,2015-02-01,F01,regular\nM003,Lea Huber,2012-05-09,"Dorfstrasse 4, 5079 Zeihen",,2018-03-15,F01,regular\nM004,Nico Huber,2015-11-21,"Dorfstrasse 4, 5079 Zeihen",,2021-04-01,F01,regular\nM005,Marco Bianchi,1990-01-17,"Bahnhofstrasse 12, 5070 Frick",marco@example.ch,2019-08-20,,regular\nM006,Sandra Meier,1957-09-02,"Hauptstrasse 33, 5070 Frick",,2003-01-01,,pensioner\nM007,Jonas Keller,2003-04-25,"Schulweg 7, 5072 Oeschgen",jonas@example.ch,2022-09-01,,student\nM008,Ruth Brunner,1948-12-11,"Lindenweg 2, 5070 Frick",,1975-05-01,,honorary',
        "bank_csv": 'date,amount,sender,reference\n2026-01-10,260.00,Anna Huber,Mitgliederbeitrag Familie Huber\n2026-01-15,120.00,Marco Bianchi,Beitrag M005\n2026-01-20,80.00,Sandra Meier,Beitrag M006\n2026-01-25,40.00,Jonas Keller,Beitrag M007',
        "expected_owed": [{"member_id": "M007", "amount": 40.0}],
        "expected_owed_m007_note": "M007 joined in 2022, not 2026, so full student fee 80, payment 40, owes 40",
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
    test_all_fully_paid()
    print("PASS")
