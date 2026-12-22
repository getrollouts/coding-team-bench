"""Test fee calculation rules from SPEC.md."""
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

def test_fee_year_detection():
    """Test that the fee year is correctly detected from bank payments."""
    output_dir = Path('/tmp/test_fee_year')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    summary_path = output_dir / 'yearly_summary.txt'
    assert summary_path.exists(), 'yearly_summary.txt was not created'
    
    content = summary_path.read_text()
    assert '2026' in content, f'Fee year 2026 should be in summary: {content}'

def test_specific_fee_amounts():
    """Test specific fee calculations from SPEC.md section 7.1."""
    output_dir = Path('/tmp/test_fees_actual')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = {row['member_id']: row['amount'] for row in reader}
    
    assert 'M017' in rows, 'M017 should be in owed.csv'
    assert rows['M017'] == '60.00', f'M017 should owe 60.00, got {rows["M017"]}'
    
    assert 'M013' in rows, 'M013 should be in owed.csv'
    assert rows['M013'] == '120.00', f'M013 should owe 120.00, got {rows["M013"]}'

def test_family_cap_f01():
    """Test F01 family cap: 120+120+60+60=360, capped at 260."""
    output_dir = Path('/tmp/test_f01')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    member_ids = {row['member_id'] for row in rows}
    for fid in ['M001', 'M002', 'M003', 'M004']:
        assert fid not in member_ids, f'F01 member {fid} should not be in owed.csv'

def test_family_cap_f03():
    """Test F03 family cap: 120+120+80=320, capped at 260."""
    output_dir = Path('/tmp/test_f03')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = {row['member_id']: row['amount'] for row in reader}
    
    assert 'M020' in rows, 'M020 should be in owed.csv'
    assert rows['M020'] == '22.50', f'M020 should owe 22.50, got {rows["M020"]}'
    assert 'M021' in rows, 'M021 should be in owed.csv'
    assert rows['M021'] == '22.50', f'M021 should owe 22.50, got {rows["M021"]}'
    assert 'M022' in rows, 'M022 should be in owed.csv'
    assert rows['M022'] == '15.00', f'M022 should owe 15.00, got {rows["M022"]}'

def test_unmatched_payments_not_in_owed():
    """Test that unmatched payments do not affect owed calculations."""
    output_dir = Path('/tmp/test_unmatched')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    member_ids = {row['member_id'] for row in rows}
    assert 'M008' not in member_ids, 'Honorary members should not be in owed'

def test_student_fee():
    """Test student fee calculations."""
    output_dir = Path('/tmp/test_student')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = {row['member_id']: row['amount'] for row in reader}
    
    assert 'M014' in rows, 'M014 should be in owed.csv'
    assert rows['M014'] == '20.00', f'M014 should owe 20.00, got {rows["M014"]}'
    assert 'M007' not in rows, 'M007 should not be in owed.csv (overpaid)'
    assert 'M022' in rows, 'M022 should be in owed.csv'
    assert rows['M022'] == '15.00', f'M022 should owe 15.00, got {rows["M022"]}'

def test_pensioner_fee():
    """Test pensioner fee calculations."""
    output_dir = Path('/tmp/test_pensioner')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = {row['member_id']: row['amount'] for row in reader}
    
    assert 'M006' not in rows, 'M006 should not be in owed.csv (fully paid)'
    assert 'M015' not in rows, 'M015 should not be in owed.csv (fully paid)'
    assert 'M008' not in rows, 'M008 should not be in owed.csv (honorary)'

def test_child_fee():
    """Test child fee calculations."""
    output_dir = Path('/tmp/test_child')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = {row['member_id']: row['amount'] for row in reader}
    
    assert 'M016' in rows, 'M016 should be in owed.csv'
    assert rows['M016'] == '60.00', f'M016 should owe 60.00, got {rows["M016"]}'
    assert 'M003' not in rows, 'M003 should not be in owed.csv (family fully paid)'
    assert 'M004' not in rows, 'M004 should not be in owed.csv (family fully paid)'

def test_late_joining_discount():
    """Test late joining discount for members joining after June 30."""
    output_dir = Path('/tmp/test_late')
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    result = run_program('examples/members.csv', 'examples/bank.csv', str(output_dir))
    assert result.returncode == 0
    
    owed_path = output_dir / 'owed.csv'
    with open(owed_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = {row['member_id']: row['amount'] for row in reader}
    
    assert 'M011' not in rows, 'M011 should not be in owed.csv (paid 60)'
    assert 'M017' in rows, 'M017 should be in owed.csv'
    assert rows['M017'] == '60.00', f'M017 should owe 60.00 (half adult fee), got {rows["M017"]}'
    assert 'M024' not in rows, 'M024 should not be in owed.csv (overpaid)'
    assert 'M005' not in rows, 'M005 should not be in owed.csv (overpaid)'
    assert 'M007' not in rows, 'M007 should not be in owed.csv (overpaid)'

if __name__ == '__main__':
    test_fee_year_detection()
    print('PASS: test_fee_year_detection')
    
    test_specific_fee_amounts()
    print('PASS: test_specific_fee_amounts')
    
    test_family_cap_f01()
    print('PASS: test_family_cap_f01')
    
    test_family_cap_f03()
    print('PASS: test_family_cap_f03')
    
    test_unmatched_payments_not_in_owed()
    print('PASS: test_unmatched_payments_not_in_owed')
    
    test_student_fee()
    print('PASS: test_student_fee')
    
    test_pensioner_fee()
    print('PASS: test_pensioner_fee')
    
    test_child_fee()
    print('PASS: test_child_fee')
    
    test_late_joining_discount()
    print('PASS: test_late_joining_discount')
    
    print('\nAll fee tests passed!')
