"""Integration tests for the full program flow (cli.py - dev-a)."""

import sys
import os
import csv
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import date
from decimal import Decimal
from kasse.models import Member, Payment
from kasse import storage, fees, matching, reminders, report


def read_owed_csv(output_dir):
    """Read owed.csv and return a dict of member_id -> amount."""
    owed_path = os.path.join(output_dir, 'owed.csv')
    result = {}
    with open(owed_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result[row['member_id']] = float(row['amount'])
    return result


def test_expected_owed_csv_with_example_data():
    """Test the expected owed.csv content when running on example data.

    This is the critical test: we compute the expected values manually
    and compare with what the program produces.

    Expected behavior based on SPEC.md:
    - F01 (Huber): 4 members, individual fees 120+120+60+60=360, capped at 260
      Proportional: M001=120/360*260=86.67, M002=86.67, M003=60/360*260=43.33, M004=43.33
      Payment: 260 from Thomas Huber (Familie Huber) -> allocated proportionally
      M001 paid: 120/360*260=86.67, owed: 0
      M002 paid: 120/360*260=86.67, owed: 0
      M003 paid: 60/360*260=43.33, owed: 0
      M004 paid: 60/360*260=43.33, owed: 0

    - F02 (Steiner): 2 members, individual fees 60+120=180 (under cap)
      M009=60, M010=120
      Payment: 180 from P. Steiner (Familie Steiner) -> allocated proportionally
      M009 paid: 60/180*180=60, owed: 0
      M010 paid: 120/180*180=120, owed: 0

    - F03 (Zimmermann): 3 members, individual fees 120+120+80=320, capped at 260
      Proportional: M020=120/320*260=97.50, M021=97.50, M022=80/320*260=65
      Payment 1: 100 from Zimmermann (Familie Zimmermann)
      Payment 2: 100 from Sabine Zimmermann
      Total family payment: 200
      M020 paid: 120/320*200=75, owed: 97.50-75=22.50
      M021 paid: 120/320*200=75, owed: 97.50-75=22.50
      M022 paid: 80/320*200=50, owed: 65-50=15.00

    Individual members:
    M005 Marco Bianchi: fee=120, paid=120, owed=0
    M006 Sandra Meier: fee=80, paid=80, owed=0
    M007 Jonas Keller: fee=80, paid=40+40=80, owed=0
    M008 Ruth Bruner: honorary, fee=0, not in owed.csv
    M011 Beat Frei: fee=60 (half), paid=60, owed=0
    M012 Claudia Müller: fee=120, paid=120, owed=0
    M013 Stefan Müller: fee=120, paid=0, owed=120
    M014 Fabienne Schmid: fee=80, paid=60, owed=20
    M015 Urs Weber: fee=80, paid=80, owed=0
    M016 Mia Weber: fee=60 (under 18), paid=0, owed=60
    M017 Daniel Graf: fee=60 (half), paid=0, owed=60
    M018 Elena Rossi: fee=120, paid=150, overpaid, owed=0
    M019 Kevin Baumann: fee=60 (under 18, full), paid=60, owed=0
    M023 Hans Fischer: honorary, fee=0, not in owed.csv
    M024 Nadine Lehmann: fee=120, paid=120, owed=0

    NOTE: The current implementation does NOT allocate family payments proportionally.
    It assigns the full amount to each matched member. This is a BUG.
    """
    # We need to compute the expected values based on what the CORRECT behavior should be
    # (proportional allocation of family payments)
    expected_owed = {
        'M013': 120.00,
        'M014': 20.00,
        'M016': 60.00,
        'M017': 60.00,
        'M020': 22.50,
        'M021': 22.50,
        'M022': 15.00,
    }

    # Run the program
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            ['bash', 'run.sh', 'examples/members.csv', 'examples/bank.csv', tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0, f"run.sh failed: {result.stderr}"

        actual_owed = read_owed_csv(tmpdir)

        print(f"\nExpected owed: {expected_owed}")
        print(f"Actual owed: {actual_owed}")

        # Check that all expected members are present
        for member_id, expected_amount in expected_owed.items():
            assert member_id in actual_owed, f"{member_id} missing from owed.csv"
            assert abs(actual_owed[member_id] - expected_amount) < 0.01, \
                f"{member_id}: expected {expected_amount}, got {actual_owed[member_id]}"

        # Check that members who should NOT be in owed.csv are not there
        members_not_in_owed = {
            'M001', 'M002', 'M003', 'M004',  # F01 fully paid
            'M005', 'M006', 'M007',  # Individual members fully paid
            'M008', 'M023',  # Honorary members
            'M009', 'M010',  # F02 fully paid
            'M011', 'M012', 'M015', 'M018', 'M019', 'M024',  # Fully paid
        }
        for member_id in members_not_in_owed:
            assert member_id not in actual_owed, \
                f"{member_id} should not be in owed.csv but is present"


def test_honorary_members_not_in_owed():
    """Honorary members should never appear in owed.csv."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            ['bash', 'run.sh', 'examples/members.csv', 'examples/bank.csv', tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0
        owed = read_owed_csv(tmpdir)
        assert 'M008' not in owed, "Honorary member M008 should not be in owed.csv"
        assert 'M023' not in owed, "Honorary member M023 should not be in owed.csv"


def test_owed_csv_format():
    """owed.csv must have exactly two columns: member_id and amount."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            ['bash', 'run.sh', 'examples/members.csv', 'examples/bank.csv', tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0
        owed_path = os.path.join(tmpdir, 'owed.csv')
        assert os.path.exists(owed_path), "owed.csv should exist"
        with open(owed_path, newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            headers = next(reader)
            assert headers == ['member_id', 'amount'], f"Expected headers ['member_id', 'amount'], got {headers}"


def test_reminder_letters_generated():
    """Reminder letter files should be generated for members with balance."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            ['bash', 'run.sh', 'examples/members.csv', 'examples/bank.csv', tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0
        # Check that some reminder files exist
        files = os.listdir(tmpdir)
        reminder_files = [f for f in files if '_reminder_' in f]
        assert len(reminder_files) > 0, "No reminder files generated"


def test_summary_generated():
    """A summary.txt file should be generated."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            ['bash', 'run.sh', 'examples/members.csv', 'examples/bank.csv', tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0
        summary_path = os.path.join(tmpdir, 'summary.txt')
        assert os.path.exists(summary_path), "summary.txt should exist"


def test_unmatched_payments_in_summary():
    """Unmatched payments should appear in the summary."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            ['bash', 'run.sh', 'examples/members.csv', 'examples/bank.csv', tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0
        summary_path = os.path.join(tmpdir, 'summary.txt')
        with open(summary_path, encoding='utf-8') as f:
            content = f.read()
        # R. Kunz should be unmatched
        assert 'R. Kunz' in content, "Unmatched payment from R. Kunz should be in summary"


def test_overpayment_not_negative():
    """Members who overpaid should have 0 owed (not negative)."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            ['bash', 'run.sh', 'examples/members.csv', 'examples/bank.csv', tmpdir],
            capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0
        owed = read_owed_csv(tmpdir)
        # Elena Rossi paid 150 but only owes 120, so she should not be in owed.csv
        assert 'M018' not in owed, "M018 overpaid and should not be in owed.csv"


if __name__ == "__main__":
    test_expected_owed_csv_with_example_data()
    print("PASS: test_expected_owed_csv_with_example_data")
    test_honorary_members_not_in_owed()
    print("PASS: test_honorary_members_not_in_owed")
    test_owed_csv_format()
    print("PASS: test_owed_csv_format")
    test_reminder_letters_generated()
    print("PASS: test_reminder_letters_generated")
    test_summary_generated()
    print("PASS: test_summary_generated")
    test_unmatched_payments_in_summary()
    print("PASS: test_unmatched_payments_in_summary")
    test_overpayment_not_negative()
    print("PASS: test_overpayment_not_negative")
    print("\nAll integration tests passed!")
