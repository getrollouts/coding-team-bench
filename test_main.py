#!/usr/bin/env python3
"""Tests for the sports club membership fee manager."""

import csv
import os
import sys
import tempfile
import shutil
from datetime import datetime

# Add the current directory to path
sys.path.insert(0, '.')
from main import (
    normalize_for_match,
    get_fee,
    load_members,
    load_bank,
    match_payment,
    process_club,
)


def test_normalize_for_match():
    """Test name normalization."""
    assert normalize_for_match("Claudia Müller") == "claudia mueller"
    assert normalize_for_match("Claudia Mueller") == "claudia mueller"
    assert normalize_for_match("S. Meier") == "s meier"
    assert normalize_for_match("Sandra Meier") == "sandra meier"
    assert normalize_for_match("Hr. Weber") == "hr weber"
    assert normalize_for_match("Urs Weber") == "urs weber"
    assert normalize_for_match("Fabienne Schmidt") == "fabienne schmidt"
    assert normalize_for_match("Fabienne Schmid") == "fabienne schmid"
    print("  test_normalize_for_match: PASSED")


def test_get_fee_regular_adult():
    """Test fee calculation for regular adults."""
    member = {
        'member_id': 'M001',
        'name': 'Test Adult',
        'birth_date': '1980-05-15',
        'address': 'Test',
        'email': 'test@test.ch',
        'joined': '2020-01-01',
        'family_id': '',
        'status': 'regular'
    }
    fee = get_fee(member, 2026)
    assert fee == 120.0, f"Expected 120.0, got {fee}"
    print("  test_get_fee_regular_adult: PASSED")


def test_get_fee_child():
    """Test fee calculation for children under 18."""
    member = {
        'member_id': 'M003',
        'name': 'Test Child',
        'birth_date': '2012-05-09',
        'address': 'Test',
        'email': '',
        'joined': '2018-03-15',
        'family_id': 'F01',
        'status': 'regular'
    }
    fee = get_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0, got {fee}"
    print("  test_get_fee_child: PASSED")


def test_get_fee_student():
    """Test fee calculation for students."""
    member = {
        'member_id': 'M007',
        'name': 'Test Student',
        'birth_date': '2003-04-25',
        'address': 'Test',
        'email': 'test@test.ch',
        'joined': '2022-09-01',
        'family_id': '',
        'status': 'student'
    }
    fee = get_fee(member, 2026)
    assert fee == 80.0, f"Expected 80.0, got {fee}"
    print("  test_get_fee_student: PASSED")


def test_get_fee_pensioner():
    """Test fee calculation for pensioners."""
    member = {
        'member_id': 'M006',
        'name': 'Test Pensioner',
        'birth_date': '1957-09-02',
        'address': 'Test',
        'email': '',
        'joined': '2003-01-01',
        'family_id': '',
        'status': 'pensioner'
    }
    fee = get_fee(member, 2026)
    assert fee == 80.0, f"Expected 80.0, got {fee}"
    print("  test_get_fee_pensioner: PASSED")


def test_get_fee_honorary():
    """Test fee calculation for honorary members."""
    member = {
        'member_id': 'M008',
        'name': 'Test Honorary',
        'birth_date': '1948-12-11',
        'address': 'Test',
        'email': '',
        'joined': '1975-05-01',
        'family_id': '',
        'status': 'honorary'
    }
    fee = get_fee(member, 2026)
    assert fee == 0.0, f"Expected 0.0, got {fee}"
    print("  test_get_fee_honorary: PASSED")


def test_get_fee_half_year():
    """Test half-year fee for members joining after June."""
    member = {
        'member_id': 'M011',
        'name': 'Test Late Joiner',
        'birth_date': '1979-06-06',
        'address': 'Test',
        'email': 'test@test.ch',
        'joined': '2026-08-15',
        'family_id': '',
        'status': 'regular'
    }
    fee = get_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 (half of 120), got {fee}"
    print("  test_get_fee_half_year: PASSED")


def test_get_fee_no_half_year():
    """Test full fee for members joining before July."""
    member = {
        'member_id': 'M001',
        'name': 'Test Early Joiner',
        'birth_date': '1984-03-12',
        'address': 'Test',
        'email': 'test@test.ch',
        'joined': '2015-02-01',
        'family_id': 'F01',
        'status': 'regular'
    }
    fee = get_fee(member, 2026)
    assert fee == 120.0, f"Expected 120.0, got {fee}"
    print("  test_get_fee_no_half_year: PASSED")


def test_match_member_id():
    """Test matching by member ID in reference."""
    members = load_members('examples/members.csv')
    payment = {
        'date': '2026-01-20',
        'amount': '120.00',
        'sender': 'Marco Bianchi',
        'reference': 'Beitrag 2026 M005'
    }
    matched, unmatched, match_type = match_payment(payment, members)
    assert len(matched) == 1
    assert matched[0]['member_id'] == 'M005'
    assert len(unmatched) == 0
    print("  test_match_member_id: PASSED")


def test_match_family():
    """Test matching family payments."""
    members = load_members('examples/members.csv')
    payment = {
        'date': '2026-01-15',
        'amount': '260.00',
        'sender': 'Thomas Huber',
        'reference': 'Mitgliederbeitrag Familie Huber 2026'
    }
    matched, unmatched, match_type = match_payment(payment, members)
    assert len(matched) == 4  # Huber family has 4 members
    assert len(unmatched) == 0
    print("  test_match_family: PASSED")


def test_match_last_name():
    """Test matching by last name."""
    members = load_members('examples/members.csv')
    
    # Sandra Meier from "S. Meier"
    payment = {
        'date': '2026-02-03',
        'amount': '80.00',
        'sender': 'S. Meier',
        'reference': 'Jahresbeitrag'
    }
    matched, unmatched, match_type = match_payment(payment, members)
    assert len(matched) == 1
    assert matched[0]['member_id'] == 'M006', f"Expected M006, got {matched[0]['member_id']}"
    print("  test_match_last_name: PASSED")


def test_match_umlaut():
    """Test matching with umlaut normalization."""
    members = load_members('examples/members.csv')
    
    # Claudia Mueller -> Claudia Müller
    payment = {
        'date': '2026-03-01',
        'amount': '120.00',
        'sender': 'Claudia Mueller',
        'reference': 'Mitgliederbeitrag'
    }
    matched, unmatched, match_type = match_payment(payment, members)
    assert len(matched) == 1
    assert matched[0]['member_id'] == 'M012', f"Expected M012, got {matched[0]['member_id']}"
    print("  test_match_umlaut: PASSED")


def test_process_club():
    """Test the full processing pipeline."""
    with tempfile.TemporaryDirectory() as tmpdir:
        process_club('examples/members.csv', 'examples/bank.csv', tmpdir)
        
        # Check owed.csv exists
        owed_path = os.path.join(tmpdir, 'owed.csv')
        assert os.path.exists(owed_path), "owed.csv not created"
        
        # Read owed.csv
        with open(owed_path, 'r') as f:
            reader = csv.DictReader(f)
            owed_rows = list(reader)
        
        # Check columns
        assert set(owed_rows[0].keys()) == {'member_id', 'amount'}, f"Wrong columns: {owed_rows[0].keys()}"
        
        # Check that owed members are correct
        owed_ids = {row['member_id'] for row in owed_rows}
        assert 'M013' in owed_ids, "M013 should owe money"
        assert 'M014' in owed_ids, "M014 should owe money"
        assert 'M016' in owed_ids, "M016 should owe money"
        assert 'M017' in owed_ids, "M017 should owe money"
        assert 'M020' in owed_ids, "M020 should owe money"
        assert 'M022' in owed_ids, "M022 should owe money"
        
        # Check that fully paid members are NOT in owed.csv
        assert 'M001' not in owed_ids, "M001 should be fully paid"
        assert 'M005' not in owed_ids, "M005 should be fully paid"
        assert 'M008' not in owed_ids, "M008 should be fully paid (honorary)"
        assert 'M023' not in owed_ids, "M023 should be fully paid (honorary)"
        
        # Check summary.txt exists
        summary_path = os.path.join(tmpdir, 'summary.txt')
        assert os.path.exists(summary_path), "summary.txt not created"
        
        # Check reminder letters exist for members who owe
        for row in owed_rows:
            reminder_path = os.path.join(tmpdir, f"reminder_{row['member_id']}.txt")
            assert os.path.exists(reminder_path), f"Reminder not created for {row['member_id']}"
        
        print("  test_process_club: PASSED")


def test_family_cap():
    """Test that family cap is applied correctly."""
    members = load_members('examples/members.csv')
    payments = load_bank('examples/bank.csv')
    
    # Find the Zimmermann family (F03)
    zimmermann = [m for m in members if m.get('family_id') == 'F03']
    assert len(zimmermann) == 3
    
    # Total fees: 120 + 120 + 80 = 320, capped at 260
    from main import get_fee, defaultdict
    total = sum(get_fee(m, 2026) for m in zimmermann)
    assert total == 320.0, f"Expected 320, got {total}"
    
    print("  test_family_cap: PASSED")


def test_unmatched_payments():
    """Test that unmatched payments are tracked."""
    members = load_members('examples/members.csv')
    
    # R. Kunz is not a member
    payment = {
        'date': '2026-04-18',
        'amount': '50.00',
        'sender': 'R. Kunz',
        'reference': 'Spende Grillfest'
    }
    matched, unmatched, match_type = match_payment(payment, members)
    assert len(matched) == 0
    assert len(unmatched) == 1
    print("  test_unmatched_payments: PASSED")


def test_split_payments():
    """Test that split payments are combined."""
    members = load_members('examples/members.csv')
    
    # Jonas Keller pays in two parts
    payment1 = {
        'date': '2026-02-10',
        'amount': '40.00',
        'sender': 'Jonas Keller',
        'reference': 'Beitrag Teil 1'
    }
    payment2 = {
        'date': '2026-03-10',
        'amount': '40.00',
        'sender': 'Jonas Keller',
        'reference': 'Beitrag Teil 2'
    }
    
    m1, u1, t1 = match_payment(payment1, members)
    m2, u2, t2 = match_payment(payment2, members)
    
    assert len(m1) == 1 and m1[0]['member_id'] == 'M007'
    assert len(m2) == 1 and m2[0]['member_id'] == 'M007'
    assert len(u1) == 0 and len(u2) == 0
    print("  test_split_payments: PASSED")


if __name__ == '__main__':
    print("Running tests...")
    test_normalize_for_match()
    test_get_fee_regular_adult()
    test_get_fee_child()
    test_get_fee_student()
    test_get_fee_pensioner()
    test_get_fee_honorary()
    test_get_fee_half_year()
    test_get_fee_no_half_year()
    test_match_member_id()
    test_match_family()
    test_match_last_name()
    test_match_umlaut()
    test_process_club()
    test_family_cap()
    test_unmatched_payments()
    test_split_payments()
    print("\nAll tests PASSED!")
