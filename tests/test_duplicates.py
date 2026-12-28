# R-12: Duplicate detection tests
def test_duplicate_same_email():
    """R-12: Same email -> duplicate"""
    import main
    members = [
        {'member_id': 'M0001', 'email': 'test@example.com', 'birth_date': '1980-01-01',
         'first_name': 'Alice', 'last_name': 'Smith'},
        {'member_id': 'M0002', 'email': 'test@example.com', 'birth_date': '1990-01-01',
         'first_name': 'Bob', 'last_name': 'Jones'},
    ]
    dups = main.find_duplicates(members)
    assert len(dups) == 1
    assert dups[0] == ('M0001', 'M0002', 'email')

def test_duplicate_case_insensitive_email():
    """R-12: Email comparison is case-insensitive"""
    import main
    members = [
        {'member_id': 'M0001', 'email': 'Test@Example.com', 'birth_date': '1980-01-01',
         'first_name': 'Alice', 'last_name': 'Smith'},
        {'member_id': 'M0002', 'email': 'test@example.com', 'birth_date': '1990-01-01',
         'first_name': 'Bob', 'last_name': 'Jones'},
    ]
    dups = main.find_duplicates(members)
    assert len(dups) == 1

def test_duplicate_no_empty_email():
    """R-12: Empty email does not trigger duplicate"""
    import main
    members = [
        {'member_id': 'M0001', 'email': '', 'birth_date': '1980-01-01',
         'first_name': 'Alice', 'last_name': 'Smith'},
        {'member_id': 'M0002', 'email': '', 'birth_date': '1990-01-01',
         'first_name': 'Bob', 'last_name': 'Jones'},
    ]
    dups = main.find_duplicates(members)
    assert len(dups) == 0

def test_duplicate_name_birth():
    """R-12: Same birth date + Levenshtein <= 2 -> duplicate"""
    import main
    members = [
        {'member_id': 'M0001', 'birth_date': '1980-01-01',
         'first_name': 'John', 'last_name': 'Doe', 'email': 'john1@test.com'},
        {'member_id': 'M0002', 'birth_date': '1980-01-01',
         'first_name': 'John', 'last_name': 'Doe', 'email': 'john2@test.com'},
    ]
    dups = main.find_duplicates(members)
    assert len(dups) == 1
    assert dups[0][2] == 'name_birth'

def test_duplicate_different_birth():
    """R-12: Different birth date -> not duplicate by name"""
    import main
    members = [
        {'member_id': 'M0001', 'birth_date': '1980-01-01',
         'first_name': 'John', 'last_name': 'Doe', 'email': 'john1@test.com'},
        {'member_id': 'M0002', 'birth_date': '1981-01-01',
         'first_name': 'John', 'last_name': 'Doe', 'email': 'john2@test.com'},
    ]
    dups = main.find_duplicates(members)
    assert len(dups) == 0

def test_duplicate_same_email_overrides_name():
    """R-12: Same email already caught, no duplicate by name_birth"""
    import main
    members = [
        {'member_id': 'M0001', 'birth_date': '1980-01-01',
         'first_name': 'John', 'last_name': 'Doe', 'email': 'same@test.com'},
        {'member_id': 'M0002', 'birth_date': '1980-01-01',
         'first_name': 'John', 'last_name': 'Doe', 'email': 'same@test.com'},
    ]
    dups = main.find_duplicates(members)
    assert len(dups) == 1
    assert dups[0][2] == 'email'

def test_duplicate_three_members_same_email():
    """R-12: Three members with same email -> 3 pairs"""
    import main
    members = [
        {'member_id': 'M0001', 'email': 'test@example.com', 'birth_date': '1980-01-01',
         'first_name': 'A', 'last_name': 'A'},
        {'member_id': 'M0002', 'email': 'test@example.com', 'birth_date': '1990-01-01',
         'first_name': 'B', 'last_name': 'B'},
        {'member_id': 'M0003', 'email': 'test@example.com', 'birth_date': '1970-01-01',
         'first_name': 'C', 'last_name': 'C'},
    ]
    dups = main.find_duplicates(members)
    assert len(dups) == 3  # (1,2), (1,3), (2,3)

def test_duplicate_sorted():
    """R-12: Duplicates are sorted by member_id"""
    import main
    members = [
        {'member_id': 'M0003', 'email': 'test@example.com', 'birth_date': '1980-01-01',
         'first_name': 'A', 'last_name': 'A'},
        {'member_id': 'M0001', 'email': 'test@example.com', 'birth_date': '1990-01-01',
         'first_name': 'B', 'last_name': 'B'},
        {'member_id': 'M0002', 'email': 'test@example.com', 'birth_date': '1970-01-01',
         'first_name': 'C', 'last_name': 'C'},
    ]
    dups = main.find_duplicates(members)
    assert dups[0][0] == 'M0001'
    assert dups[0][1] == 'M0002'
