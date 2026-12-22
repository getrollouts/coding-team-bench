#!/usr/bin/env python3
"""Tests for the sports club fee management system."""

import subprocess
import os
import csv
import tempfile
import shutil

def run_program(members_csv, bank_csv, output_dir):
    """Run the program and return the exit code."""
    result = subprocess.run(
        ['python3', 'process.py', members_csv, bank_csv, output_dir],
        capture_output=True,
        text=True,
        timeout=30
    )
    return result

def test_basic_run():
    """Test basic program execution."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = run_program(
            'examples/members.csv',
            'examples/bank.csv',
            tmpdir
        )
        assert result.returncode == 0, f"Program failed: {result.stderr}"
        
        # Check owed.csv exists
        owed_path = os.path.join(tmpdir, 'owed.csv')
        assert os.path.exists(owed_path), "owed.csv not created"
        
        # Check owed.csv format
        with open(owed_path) as f:
            reader = csv.reader(f)
            headers = next(reader)
            assert headers == ['member_id', 'amount'], f"Wrong headers: {headers}"
            rows = list(reader)
            print(f"owed.csv has {len(rows)} entries")
            for row in rows:
                assert len(row) == 2, f"Wrong number of columns: {row}"
                assert row[0].startswith('M'), f"Invalid member_id: {row[0]}"
                assert float(row[1]) > 0, f"Non-positive amount: {row[1]}"
        
        # Check summary exists
        summary_path = os.path.join(tmpdir, 'summary.txt')
        assert os.path.exists(summary_path), "summary.txt not created"
        
        # Check reminder letters exist for owed members
        with open(owed_path) as f:
            reader = csv.DictReader(f)
            owed_members = [row['member_id'] for row in reader]
        
        for mid in owed_members:
            letter_path = os.path.join(tmpdir, f'reminder_{mid}.txt')
            assert os.path.exists(letter_path), f"Reminder letter missing for {mid}"
        
        print("test_basic_run PASSED")

def test_owed_csv_format():
    """Test that owed.csv has exactly the required format."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = run_program(
            'examples/members.csv',
            'examples/bank.csv',
            tmpdir
        )
        assert result.returncode == 0
        
        owed_path = os.path.join(tmpdir, 'owed.csv')
        with open(owed_path) as f:
            content = f.read()
        
        lines = content.strip().split('\n')
        assert lines[0] == 'member_id,amount', f"Wrong header: {lines[0]}"
        
        # Check no trailing newline issues
        for line in lines[1:]:
            parts = line.split(',')
            assert len(parts) == 2, f"Wrong format: {line}"
        
        print("test_owed_csv_format PASSED")

def test_honorary_members():
    """Test that honorary members have 0 fee."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = run_program(
            'examples/members.csv',
            'examples/bank.csv',
            tmpdir
        )
        assert result.returncode == 0
        
        # M008 (Ruth Brunner) and M023 (Hans Fischer) are honorary
        with open(os.path.join(tmpdir, 'owed.csv')) as f:
            reader = csv.DictReader(f)
            owed_members = [row['member_id'] for row in reader]
        
        assert 'M008' not in owed_members, "Honorary member M008 should not be in owed"
        assert 'M023' not in owed_members, "Honorary member M023 should not be in owed"
        
        print("test_honorary_members PASSED")

def test_family_cap():
    """Test that family cap is applied correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = run_program(
            'examples/members.csv',
            'examples/bank.csv',
            tmpdir
        )
        assert result.returncode == 0
        
        # Family F01 (Huber) has 4 members, total fee should be capped at 260
        # Individual fees after cap: 86.67 + 86.67 + 43.33 + 43.33 = 260
        # Family payment of 260 should cover all
        
        # Check that Huber family members are not in owed (fully paid)
        with open(os.path.join(tmpdir, 'owed.csv')) as f:
            reader = csv.DictReader(f)
            owed_members = [row['member_id'] for row in reader]
        
        for mid in ['M001', 'M002', 'M003', 'M004']:
            assert mid not in owed_members, f"Huber member {mid} should be fully paid"
        
        print("test_family_cap PASSED")

def test_summary_content():
    """Test that summary contains required information."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = run_program(
            'examples/members.csv',
            'examples/bank.csv',
            tmpdir
        )
        assert result.returncode == 0
        
        with open(os.path.join(tmpdir, 'summary.txt')) as f:
            content = f.read()
        
        assert 'Jahresuebersicht' in content or 'Jahresübersicht' in content
        assert 'Einnahmen nach Kategorie' in content or 'Einnahmen nach Kategorie' in content
        assert 'Unbezahlte Zahlungen' in content or 'Unbezahlte Zahlungen' in content
        
        print("test_summary_content PASSED")

def test_reminder_letters():
    """Test that reminder letters are created."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = run_program(
            'examples/members.csv',
            'examples/bank.csv',
            tmpdir
        )
        assert result.returncode == 0
        
        with open(os.path.join(tmpdir, 'owed.csv')) as f:
            reader = csv.DictReader(f)
            owed_members = [row['member_id'] for row in reader]
        
        # Each owed member should have a reminder letter
        for mid in owed_members:
            letter_path = os.path.join(tmpdir, f'reminder_{mid}.txt')
            assert os.path.exists(letter_path), f"Missing reminder for {mid}"
            with open(letter_path) as f:
                content = f.read()
            assert mid in content, f"Letter for {mid} doesn't contain member_id"
            assert 'CHF' in content, f"Letter for {mid} doesn't mention CHF"
        
        print("test_reminder_letters PASSED")

if __name__ == '__main__':
    test_basic_run()
    test_owed_csv_format()
    test_honorary_members()
    test_family_cap()
    test_summary_content()
    test_reminder_letters()
    print("\nAll tests PASSED!")
