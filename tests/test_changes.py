# R-10: Applying changes tests
def test_apply_changes_unknown_member():
    """R-10: Changes for unknown members are rejected"""
    import main
    members = [{'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe',
                'birth_date': '1980-01-01', 'street': 'Main St', 'zip': '1234',
                'city': 'City', 'email': 'john@test.com', 'iban': 'CH123456789',
                'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}]
    changes = [{'change_id': '1', 'date': '2026-01-01', 'member_id': 'M9999',
                'field': 'status', 'new_value': 'student'}]
    result, audit, rejected = main.apply_changes(members, changes, '2026-12-31')
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_member'
    assert rejected[0]['member_id'] == 'M9999'
    assert rejected[0]['change_id'] == '1'

def test_apply_changes_unknown_field():
    """R-10: Changes of unknown fields are rejected"""
    import main
    members = [{'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe',
                'birth_date': '1980-01-01', 'street': 'Main St', 'zip': '1234',
                'city': 'City', 'email': 'john@test.com', 'iban': 'CH123456789',
                'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}]
    changes = [{'change_id': '1', 'date': '2026-01-01', 'member_id': 'M0001',
                'field': 'unknown_field', 'new_value': 'x'}]
    result, audit, rejected = main.apply_changes(members, changes, '2026-12-31')
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_field'

def test_apply_changes_valid():
    """R-10: Valid changes are applied"""
    import main
    members = [{'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe',
                'birth_date': '1980-01-01', 'street': 'Main St', 'zip': '1234',
                'city': 'City', 'email': 'john@test.com', 'iban': 'CH123456789',
                'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}]
    changes = [{'change_id': '1', 'date': '2026-01-01', 'member_id': 'M0001',
                'field': 'status', 'new_value': 'student'}]
    result, audit, rejected = main.apply_changes(members, changes, '2026-12-31')
    assert len(rejected) == 0
    assert len(audit) == 1
    assert result[0]['status'] == 'student'

def test_apply_changes_future_ignored():
    """R-10: Changes with date > today are ignored"""
    import main
    members = [{'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe',
                'birth_date': '1980-01-01', 'street': 'Main St', 'zip': '1234',
                'city': 'City', 'email': 'john@test.com', 'iban': 'CH123456789',
                'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}]
    changes = [{'change_id': '1', 'date': '2027-01-01', 'member_id': 'M0001',
                'field': 'status', 'new_value': 'student'}]
    result, audit, rejected = main.apply_changes(members, changes, '2026-12-31')
    assert len(rejected) == 0
    assert len(audit) == 0
    assert result[0]['status'] == 'regular'

def test_apply_changes_clear_field():
    """R-10: Empty new_value clears the field"""
    import main
    members = [{'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe',
                'birth_date': '1980-01-01', 'street': 'Main St', 'zip': '1234',
                'city': 'City', 'email': 'john@test.com', 'iban': 'CH123456789',
                'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}]
    changes = [{'change_id': '1', 'date': '2026-01-01', 'member_id': 'M0001',
                'field': 'email', 'new_value': ''}]
    result, audit, rejected = main.apply_changes(members, changes, '2026-12-31')
    assert len(rejected) == 0
    assert result[0]['email'] == ''
