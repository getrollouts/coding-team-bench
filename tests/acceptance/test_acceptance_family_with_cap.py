"""End-to-end acceptance test for scenario family_with_cap."""
import csv
import os
import subprocess
import sys
import tempfile


def test_family_with_cap():
    """Run the program on family_with_cap data and compare owed.csv with expected_owed."""
    members_csv_content = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Parent One,1980-01-01,100 Family St,parent1@example.com,2010-01-01,F01,regular
M002,Parent Two,1982-02-02,100 Family St,parent2@example.com,2010-01-01,F01,regular
M003,Child One,2010-03-03,100 Family St,,2015-01-01,F01,regular
M004,Child Two,2012-04-04,100 Family St,,2015-01-01,F01,regular
"""
    bank_csv_content = """date,amount,sender,reference
2026-06-15,260.00,Parent One,Familie Familie One
"""
    expected_owed = []

    with tempfile.TemporaryDirectory() as tmp_out:
        members_path = os.path.join(tmp_out, 'members.csv')
        with open(members_path, 'w') as f:
            f.write(members_csv_content)

        bank_path = os.path.join(tmp_out, 'bank.csv')
        with open(bank_path, 'w') as f:
            f.write(bank_csv_content)

        result = subprocess.run(
            ['bash', 'run.sh', members_path, bank_path, tmp_out],
            capture_output=True, text=True, timeout=120
        )
        assert result.returncode == 0, "run.sh failed: " + result.stderr

        expected = {}
        for item in expected_owed:
            expected[item["member_id"]] = float(item["amount"])

        owed_path = os.path.join(tmp_out, 'owed.csv')
        assert os.path.exists(owed_path), "owed.csv was not created"

        actual = {}
        with open(owed_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                actual[row['member_id'].strip()] = float(row['amount'].strip())

        all_keys = sorted(set(expected.keys()) | set(actual.keys()))
        errors = []
        for key in all_keys:
            exp_val = expected.get(key, 0.0)
            act_val = actual.get(key, 0.0)
            if abs(exp_val - act_val) >= 0.005:
                errors.append("  %s: expected %.2f, got %.2f" % (key, exp_val, act_val))

        assert not errors, "owed.csv mismatch for family_with_cap:\n" + "\n".join(errors)


if __name__ == "__main__":
    test_family_with_cap()
    print("PASS: test_acceptance")
