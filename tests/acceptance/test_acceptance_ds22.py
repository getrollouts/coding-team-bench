"""End-to-end acceptance test for scenario ds22."""
import csv
import os
import subprocess
import sys
import tempfile
import shutil


def test_acceptance_ds22():
    """Run the program on ds22 data and compare owed.csv with expected_owed."""
    acc_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'acceptance', 'ds22')
    members_csv = os.path.join(acc_dir, 'members.csv')
    bank_csv = os.path.join(acc_dir, 'bank.csv')
    expected_csv = os.path.join(acc_dir, 'expected_owed.csv')
    
    with tempfile.TemporaryDirectory() as tmp_out:
        result = subprocess.run(
            ['bash', 'run.sh', members_csv, bank_csv, tmp_out],
            capture_output=True, text=True, timeout=120
        )
        assert result.returncode == 0, f"run.sh failed: {result.stderr}"
        
        owed_path = os.path.join(tmp_out, 'owed.csv')
        assert os.path.exists(owed_path), "owed.csv was not created"
        
        # Read expected
        expected = {}
        with open(expected_csv, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                expected[row['member_id'].strip()] = float(row['amount'].strip())
        
        # Read actual
        actual = {}
        with open(owed_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                actual[row['member_id'].strip()] = float(row['amount'].strip())
        
        # Compare
        all_keys = sorted(set(expected.keys()) | set(actual.keys()))
        errors = []
        for key in all_keys:
            exp_val = expected.get(key, 0.0)
            act_val = actual.get(key, 0.0)
            if abs(exp_val - act_val) >= 0.005:
                errors.append(f"  {key}: expected {exp_val:.2f}, got {act_val:.2f}")
        
        assert not errors, f"owed.csv mismatch for ds22:\n" + "\n".join(errors)


if __name__ == "__main__":
    test_acceptance_ds22()
    print("PASS: test_acceptance_ds22")
