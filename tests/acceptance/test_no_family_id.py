"""Acceptance test for no_family_id."""
import subprocess
import tempfile
import os
import csv

def test_no_family_id():
    members_csv = (
        "member_id,name,birth_date,address,email,joined,family_id,status\n"
        "M001,Anna Huber,1984-03-12,\"Dorfstrasse 4, 5079 Zeihen\",anna.huber@example.ch,2015-02-01,,regular\n"
        "M002,Thomas Huber,1982-07-30,\"Dorfstrasse 4, 5079 Zeihen\",t.huber@example.ch,2015-02-01,,student\n"
        "M003,Lea Huber,2012-05-09,\"Dorfstrasse 4, 5079 Zeihen\",,2018-03-15,,pensioner\n"
        "M004,Nico Huber,2015-11-21,\"Dorfstrasse 4, 5079 Zeihen\",,2021-04-01,,honorary"
    )
    bank_csv = (
        "date,amount,sender,reference\n"
        "2026-01-15,120.00,Anna Huber,Beitrag\n"
        "2026-02-15,80.00,Thomas Huber,Beitrag\n"
        "2026-03-15,80.00,Lea Huber,Beitrag"
    )
    expected_owed = []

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

        assert len(actual_owed) == 0, f"Expected no owed members, got {actual_owed}"
