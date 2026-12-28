"""Tests for R-12: Duplicate detection."""
import sys
sys.path.insert(0, '..')
from run import find_duplicates

def test_email_duplicate():
    members = [
        {"member_id": "M001", "email": "test@example.ch", "birth_date": "1990-01-01"},
        {"member_id": "M002", "email": "test@example.ch", "birth_date": "1990-02-02"},
    ]
    dups = find_duplicates(members)
    assert ("M001", "M002", "email") in dups

def test_no_duplicate():
    members = [
        {"member_id": "M001", "email": "a@example.ch", "birth_date": "1990-01-01"},
        {"member_id": "M002", "email": "b@example.ch", "birth_date": "1990-02-02"},
    ]
    dups = find_duplicates(members)
    assert len(dups) == 0

def test_email_case_insensitive():
    members = [
        {"member_id": "M001", "email": "Test@Example.ch", "birth_date": "1990-01-01"},
        {"member_id": "M002", "email": "test@example.ch", "birth_date": "1990-02-02"},
    ]
    dups = find_duplicates(members)
    assert ("M001", "M002", "email") in dups

def test_name_birth_duplicate():
    members = [
        {"member_id": "M001", "first_name": "Hans", "last_name": "Müller", "birth_date": "1990-01-01", "email": "a@b.ch"},
        {"member_id": "M002", "first_name": "Hans", "last_name": "Muller", "birth_date": "1990-01-01", "email": "c@d.ch"},
    ]
    dups = find_duplicates(members)
    # After normalization: hans muller == hans muller, same birth date
    assert any(d[0] == "M001" and d[1] == "M002" and d[2] == "name_birth" for d in dups)

if __name__ == "__main__":
    test_email_duplicate()
    test_no_duplicate()
    test_email_case_insensitive()
    test_name_birth_duplicate()
    print("All duplicate tests passed!")
