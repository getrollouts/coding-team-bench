"""Test that the expected owed.csv matches the SPEC.md specification."""
import csv
from pathlib import Path
import subprocess
import shutil

def run_program(members_csv, bank_csv, output_dir):
    """Run the program with given inputs."""
    result = subprocess.run(
        ['bash', 'run.sh', members_csv, bank_csv, output_dir],
        capture_output=True, text=True, timeout=60
    )
    return result

def test_expected_owed_csv_content():
    """Test that owed.csv matches the expected output from SPEC.md section 7.5."""
    output_dir = Path('/tmp/test_owed_output')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0, f"Program failed: {result.stderr}"
    
    owed_path = output_dir / 'owed.csv'
    assert owed_path.exists(), "owed.csv was not created"
    
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    # Check columns
    assert set(reader.fieldnames) == {'member_id', 'amount'}, f"Wrong columns: {reader.fieldnames}"
    
    # Expected content from SPEC.md section 7.5
    expected = {
        'M013': '120.00',
        'M014': '20.00',
        'M016': '60.00',
        'M017': '60.00',
        'M020': '22.50',
        'M021': '22.50',
        'M022': '15.00',
    }
    
    # Check number of rows
    assert len(rows) == len(expected), f"Expected {len(expected)} rows, got {len(rows)}"
    
    # Check each row
    for row in rows:
        member_id = row['member_id']
        amount = row['amount']
        assert member_id in expected, f"Unexpected member_id: {member_id}"
        assert amount == expected[member_id], f"For {member_id}: expected {expected[member_id]}, got {amount}"
    
    # Check that all expected members are present
    actual_ids = {row['member_id'] for row in rows}
    assert actual_ids == set(expected.keys()), f"Missing members: {set(expected.keys()) - actual_ids}, Extra: {actual_ids - set(expected.keys())}"

def test_honorary_members_not_in_owed():
    """Honorary members (M008, M023) should not appear in owed.csv."""
    output_dir = Path('/tmp/test_honorary_output')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    member_ids = {row['member_id'] for row in rows}
    assert 'M008' not in member_ids, "Honorary member M008 should not be in owed.csv"
    assert 'M023' not in member_ids, "Honorary member M023 should not be in owed.csv"

def test_overpaid_members_not_in_owed():
    """Members who overpaid (M005, M007, M018, M024) should not appear in owed.csv."""
    output_dir = Path('/tmp/test_overpaid_output')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    member_ids = {row['member_id'] for row in rows}
    assert 'M005' not in member_ids, "Overpaid member M005 should not be in owed.csv"
    assert 'M007' not in member_ids, "Overpaid member M007 should not be in owed.csv"
    assert 'M018' not in member_ids, "Overpaid member M018 should not be in owed.csv"
    assert 'M024' not in member_ids, "Overpaid member M024 should not be in owed.csv"

def test_fully_paid_family_members_not_in_owed():
    """Family members who are fully paid (F01, F02) should not appear in owed.csv."""
    output_dir = Path('/tmp/test_family_paid_output')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    member_ids = {row['member_id'] for row in rows}
    # F01 members: M001, M002, M003, M004 - all fully paid
    assert 'M001' not in member_ids, "F01 member M001 should not be in owed.csv"
    assert 'M002' not in member_ids, "F01 member M002 should not be in owed.csv"
    assert 'M003' not in member_ids, "F01 member M003 should not be in owed.csv"
    assert 'M004' not in member_ids, "F01 member M004 should not be in owed.csv"
    # F02 members: M009, M010 - all fully paid
    assert 'M009' not in member_ids, "F02 member M009 should not be in owed.csv"
    assert 'M010' not in member_ids, "F02 member M010 should not be in owed.csv"

def test_amount_format():
    """Test that amounts are formatted with exactly 2 decimal places."""
    output_dir = Path('/tmp/test_format_output')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r') as f:
        content = f.read()
    
    # Check that amounts have 2 decimal places
    lines = content.strip().split('\n')
    for line in lines[1:]:  # Skip header
        parts = line.split(',')
        amount = parts[1]
        assert '.' in amount, f"Amount should have decimal point: {amount}"
        decimal_part = amount.split('.')[1]
        assert len(decimal_part) == 2, f"Amount should have 2 decimal places: {amount}"

def test_owed_csv_sorted():
    """Test that owed.csv is sorted by member_id."""
    output_dir = Path('/tmp/test_sorted_output')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    member_ids = [row['member_id'] for row in rows]
    assert member_ids == sorted(member_ids), f"owed.csv should be sorted by member_id, got {member_ids}"

if __name__ == '__main__':
    test_expected_owed_csv_content()
    print('PASS: test_expected_owed_csv_content')
    
    test_honorary_members_not_in_owed()
    print('PASS: test_honorary_members_not_in_owed')
    
    test_overpaid_members_not_in_owed()
    print('PASS: test_overpaid_members_not_in_owed')
    
    test_fully_paid_family_members_not_in_owed()
    print('PASS: test_fully_paid_family_members_not_in_owed')
    
    test_amount_format()
    print('PASS: test_amount_format')
    
    test_owed_csv_sorted()
    print('PASS: test_owed_csv_sorted')
    
    print('\nAll tests passed!')
