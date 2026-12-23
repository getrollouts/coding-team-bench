"""End-to-end acceptance test for scenario family_partial_payment."""
import csv
import os
import subprocess
import sys
import tempfile


def test_family_partial_payment():
    """Run the program on family_partial_payment data and compare owed.csv with expected_owed."""
    members_csv_content = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Parent A,1980-01-01,333 Family St,parenta@example.com,2010-01-01,F01,regular
M002,Child B,2010-02-02,333 Family St,,2015-01-01,F01,regular
"""
    bank_csv_content = """date,amount,sender,reference
2026-06-01,100.00,Parent A,Familie FamilyA
"""
    expected_owed = [{'member_id': 'M001', 'amount': 70.0}, {'member_id': 'M002', 'amount': 90.0}]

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

        assert not errors, "owed.csv mismatch for family_partial_payment:\n" + "\n".join(errors)


if __name__ == "__main__":
    test_family_partial_payment()
    print("PASS: test_acceptance")
