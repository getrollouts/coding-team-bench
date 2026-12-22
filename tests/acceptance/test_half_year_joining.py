"""Acceptance test for half_year_joining."""
import subprocess
import tempfile
import os
import csv

def test_half_year_joining():
    members_csv = (
        "member_id,name,birth_date,address,email,joined,family_id,status\n"
        "M001,Anna Huber,1984-03-12,\"Dorfstrasse 4, 5079 Zeihen\",anna.huber@example.ch,2026-07-01,,regular\n"
        "M002,Thomas Huber,1982-07-30,\"Dorfstrasse 4, 5079 Zeihen\",t.huber@example.ch,2026-08-15,,student\n"
        "M003,Lea Huber,2012-05-09,\"Dorfstrasse 4, 5079 Zeihen\",,2026-09-01,,pensioner\n"
        "M004,Nico Huber,2015-11-21,\"Dorfstrasse 4, 5079 Zeihen\",,2026-01-01,,regular\n"
        "M005,Karl Meier,1990-01-17,\"Bahnhofstrasse 12, 5070 Frick\",karl.m@example.ch,2026-06-30,,regular"
    )
    bank_csv = (
        "date,amount,sender,reference\n"
        "2026-05-01,60.00,Anna Huber,Beitrag\n"
        "2026-05-01,40.00,Thomas Huber,Beitrag\n"
        "2026-05-01,40.00,Lea Huber,Beitrag\n"
        "2026-05-01,60.00,Nico Huber,Beitrag"
    )
    expected_owed = [
        {"member_id": "M005", "amount": 120.00},
    ]

    with tempfile.TemporaryDirectory() as tmpdir:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        out_path = os.path.join(tmpdir, "output")

        with open(members_path, "w") as f:
            f.write(members_csv)
        with open(bank_path, "w") as f:
            f.write(bank_csv)
        os.makedirs(out_path)

        result = subprocess.run(
            ["bash", "run.sh", members_path, bank_path, out_path],
            capture_output=True, text=True, timeout=60
        )
        assert result.returncode == 0, f"run.sh failed: {result.stderr}"

        owed_path = os.path.join(out_path, "owed.csv")
        assert os.path.exists(owed_path), "owed.csv not created"

        with open(owed_path, "r") as f:
            reader = csv.DictReader(f)
            actual_owed = list(reader)

        actual = [(row["member_id"], round(float(row["amount"]), 2)) for row in actual_owed]
        expected = [(e["member_id"], e["amount"]) for e in expected_owed]

        assert actual == expected, f"Expected {expected}, got {actual}"
