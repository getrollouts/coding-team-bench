# Tests for R-12: Duplicate detection
from processor import find_duplicates


def test_email_duplicate():
    """R-12a: Same email detected as duplicate"""
    members = [
        {'member_id': 'M0001', 'first_name': 'Hans', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'email': 'hans@example.ch', 'iban': '', 'family_id': ''},
        {'member_id': 'M0002', 'first_name': 'Hans', 'last_name': 'Mueller', 'birth_date': '1990-01-01',
         'email': 'hans@example.ch', 'iban': '', 'family_id': ''}
    ]
    dups = find_duplicates(members)
    assert len(dups) >= 1
    assert ('M0001', 'M0002', 'email') in dups


def test_name_birth_duplicate():
    """R-12b: Same name (normalized) + birth date detected"""
    members = [
        {'member_id': 'M0001', 'first_name': 'Björn', 'last_name': 'Baumgartner', 'birth_date': '1990-01-01',
         'email': '', 'iban': '', 'family_id': ''},
        {'member_id': 'M0002', 'first_name': 'Bjoern', 'last_name': 'Baumgartner', 'birth_date': '1990-01-01',
         'email': '', 'iban': '', 'family_id': ''}
    ]
    dups = find_duplicates(members)
    assert len(dups) >= 1
    assert ('M0001', 'M0002', 'name_birth') in dups


def test_no_duplicate():
    """No duplicate when different emails and names"""
    members = [
        {'member_id': 'M0001', 'first_name': 'Hans', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'email': 'hans@example.ch', 'iban': '', 'family_id': ''},
        {'member_id': 'M0002', 'first_name': 'Peter', 'last_name': 'Schmidt', 'birth_date': '1990-01-01',
         'email': 'peter@example.ch', 'iban': '', 'family_id': ''}
    ]
    dups = find_duplicates(members)
    assert len(dups) == 0


def test_duplicate_order():
    """Duplicates are ordered by member_id"""
    members = [
        {'member_id': 'M0003', 'first_name': 'Hans', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'email': 'hans@example.ch', 'iban': '', 'family_id': ''},
        {'member_id': 'M0001', 'first_name': 'Hans', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'email': 'hans@example.ch', 'iban': '', 'family_id': ''},
        {'member_id': 'M0002', 'first_name': 'Hans', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'email': 'hans@example.ch', 'iban': '', 'family_id': ''}
    ]
    dups = find_duplicates(members)
    # Should be ordered: M0001-M0002, M0001-M0003, M0002-M0003
    assert dups[0][0] < dups[0][1]
    assert dups[1][0] < dups[1][1]
    assert dups[2][0] < dups[2][1]
