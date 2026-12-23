"""End-to-end acceptance test for scenario half_year_rule."""
import csv
import os
import subprocess
import sys
import tempfile


def test_half_year_rule():
    """Run the program on half_year_rule data and compare owed.csv with expected_owed."""
    members_csv_content = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Late Joiner,1990-03-15,321 Pine St,late@example.com,2026-07-15,,regular
"""
    bank_csv_content = """date,amount,sender,reference
"""
    expected_owed = [{'member_id': 'M001', 'amount': 60.0}]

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

        assert not errors, "owed.csv mismatch for half_year_rule:\n" + "\n".join(errors)


if __name__ == "__main__":
    test_half_year_rule()
    print("PASS: test_acceptance")
