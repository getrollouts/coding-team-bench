"""Acceptance test for family_cap_applied."""
import subprocess
import tempfile
import os
import csv

def test_family_cap_applied():
    members_csv = (
        "member_id,name,birth_date,address,email,joined,family_id,status\n"
        "M001,Anna Huber,1984-03-12,\"Dorfstrasse 4, 5079 Zeihen\",anna.huber@example.ch,2015-02-01,F01,regular\n"
        "M002,Thomas Huber,1982-07-30,\"Dorfstrasse 4, 5079 Zeihen\",t.huber@example.ch,2015-02-01,F01,regular\n"
        "M003,Lea Huber,2012-05-09,\"Dorfstrasse 4, 5079 Zeihen\",,2018-03-15,F01,regular\n"
        "M004,Nico Huber,2015-11-21,\"Dorfstrasse 4, 5079 Zeihen\",,2021-04-01,F01,regular"
    )
    bank_csv = (
        "date,amount,sender,reference\n"
        "2026-03-01,200.00,Thomas Huber,Familie Huber"
    )
    expected_owed = [
        {"member_id": "M001", "amount": 20.00},
        {"member_id": "M002", "amount": 20.00},
        {"member_id": "M003", "amount": 10.00},
        {"member_id": "M004", "amount": 10.00},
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
