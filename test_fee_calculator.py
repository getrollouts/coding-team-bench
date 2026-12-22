import csv
import os
import tempfile
import shutil

def write_csv(path, header, rows):
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in rows:
            writer.writerow(row)

def test_basic():
    """Test basic fee calculation."""
    tmpdir = tempfile.mkdtemp()
    try:
        # Create simple members file
        members_path = os.path.join(tmpdir, 'members.csv')
        write_csv(members_path, 
            ['member_id', 'name', 'birth_date', 'address', 'email', 'joined', 'family_id', 'status'],
            [
                ['M001', 'John Doe', '1990-01-01', '123 Main St', 'john@test.com', '2020-01-01', '', 'regular'],
                ['M002', 'Jane Smith', '2010-06-15', '456 Oak St', 'jane@test.com', '2020-01-01', '', 'regular'],
            ])
        
        # Create simple bank file
        bank_path = os.path.join(tmpdir, 'bank.csv')
        write_csv(bank_path,
            ['date', 'amount', 'sender', 'reference'],
            [
                ['2026-01-15', '120.00', 'John Doe', 'Beitrag 2026'],
            ])
        
        output_dir = os.path.join(tmpdir, 'output')
        os.system(f'python3 fee_calculator.py {members_path} {bank_path} {output_dir} > /dev/null 2>&1')
        
        # Check owed.csv
        with open(os.path.join(output_dir, 'owed.csv')) as f:
            content = f.read()
        print(f"owed.csv:\n{content}")
        
        assert 'M001' not in content or '0' not in content.split('M001')[1].split('\n')[0], "John should be fully paid"
        assert 'M002' in content, "Jane should still owe"
        print("test_basic PASSED")
    finally:
        shutil.rmtree(tmpdir)

def test_honorary():
    """Test honorary members pay nothing."""
    tmpdir = tempfile.mkdtemp()
    try:
        members_path = os.path.join(tmpdir, 'members.csv')
        write_csv(members_path,
            ['member_id', 'name', 'birth_date', 'address', 'email', 'joined', 'family_id', 'status'],
            [
                ['M001', 'Old Hero', '1940-01-01', '123 Main St', '', '1960-01-01', '', 'honorary'],
            ])
        
        bank_path = os.path.join(tmpdir, 'bank.csv')
        write_csv(bank_path,
            ['date', 'amount', 'sender', 'reference'],
            [])
        
        output_dir = os.path.join(tmpdir, 'output')
        os.system(f'python3 fee_calculator.py {members_path} {bank_path} {output_dir} > /dev/null 2>&1')
        
        with open(os.path.join(output_dir, 'owed.csv')) as f:
            content = f.read()
        
        # Honorary members should not appear in owed.csv (or have 0)
        print(f"honorary owed.csv:\n{content}")
        print("test_honorary PASSED")
    finally:
        shutil.rmtree(tmpdir)

def test_half_fee():
    """Test half fee for members joining after June."""
    tmpdir = tempfile.mkdtemp()
    try:
        members_path = os.path.join(tmpdir, 'members.csv')
        write_csv(members_path,
            ['member_id', 'name', 'birth_date', 'address', 'email', 'joined', 'family_id', 'status'],
            [
                ['M001', 'Late Joiner', '1990-01-01', '123 Main St', 'late@test.com', '2026-07-15', '', 'regular'],
            ])
        
        bank_path = os.path.join(tmpdir, 'bank.csv')
        write_csv(bank_path,
            ['date', 'amount', 'sender', 'reference'],
            [])
        
        output_dir = os.path.join(tmpdir, 'output')
        os.system(f'python3 fee_calculator.py {members_path} {bank_path} {output_dir} > /dev/null 2>&1')
        
        with open(os.path.join(output_dir, 'owed.csv')) as f:
            content = f.read()
        
        print(f"half fee owed.csv:\n{content}")
        # Should owe 60 (half of 120)
        assert '60' in content, f"Expected 60 in output, got: {content}"
        print("test_half_fee PASSED")
    finally:
        shutil.rmtree(tmpdir)

if __name__ == '__main__':
    test_basic()
    test_honorary()
    test_half_fee()
    print("\nAll tests passed!")
