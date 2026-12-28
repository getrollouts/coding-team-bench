# Tests for R-10: Member changes
from datetime import date
from processor import apply_changes, parse_date


def test_apply_status_change():
    """R-10: Status change is applied"""
    members = [{'member_id': 'M0001', 'status': 'regular', 'first_name': 'Hans', 'last_name': 'Müller',
                'birth_date': '1990-01-01', 'street': '', 'zip': '', 'city': '',
                'email': '', 'iban': '', 'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    changes = [
        {'change_id': '1', 'date': '2026-03-15', 'member_id': 'M0001', 'field': 'status', 'new_value': 'student'}
    ]
    today = date(2026, 12, 31)
    members, audit, rejected = apply_changes(members, changes, today)
    assert members[0]['status'] == 'student'
    assert len(audit) == 1
    assert audit[0]['field'] == 'status'
    assert audit[0]['old_value'] == 'regular'
    assert audit[0]['new_value'] == 'student'


def test_apply_unknown_member():
    """R-10: Change for unknown member is rejected"""
    members = [{'member_id': 'M0001', 'status': 'regular', 'first_name': 'Hans', 'last_name': 'Müller',
                'birth_date': '1990-01-01', 'street': '', 'zip': '', 'city': '',
                'email': '', 'iban': '', 'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    changes = [
        {'change_id': '1', 'date': '2026-03-15', 'member_id': 'M9999', 'field': 'status', 'new_value': 'student'}
    ]
    today = date(2026, 12, 31)
    members, audit, rejected = apply_changes(members, changes, today)
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_member'


def test_apply_unknown_field():
    """R-10: Change of unknown field is rejected"""
    members = [{'member_id': 'M0001', 'status': 'regular', 'first_name': 'Hans', 'last_name': 'Müller',
                'birth_date': '1990-01-01', 'street': '', 'zip': '', 'city': '',
                'email': '', 'iban': '', 'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    changes = [
        {'change_id': '1', 'date': '2026-03-15', 'member_id': 'M0001', 'field': 'member_id', 'new_value': 'M0002'}
    ]
    today = date(2026, 12, 31)
    members, audit, rejected = apply_changes(members, changes, today)
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_field'


def test_apply_future_change_ignored():
    """R-10: Changes with date > today are ignored"""
    members = [{'member_id': 'M0001', 'status': 'regular', 'first_name': 'Hans', 'last_name': 'Müller',
                'birth_date': '1990-01-01', 'street': '', 'zip': '', 'city': '',
                'email': '', 'iban': '', 'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    changes = [
        {'change_id': '1', 'date': '2027-03-15', 'member_id': 'M0001', 'field': 'status', 'new_value': 'student'}
    ]
    today = date(2026, 12, 31)
    members, audit, rejected = apply_changes(members, changes, today)
    assert members[0]['status'] == 'regular'
    assert len(audit) == 0


def test_apply_non_status_change():
    """R-10: Non-status changes update the field directly"""
    members = [{'member_id': 'M0001', 'status': 'regular', 'first_name': 'Hans', 'last_name': 'Müller',
                'birth_date': '1990-01-01', 'street': 'Old St', 'zip': '', 'city': '',
                'email': '', 'iban': '', 'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    changes = [
        {'change_id': '1', 'date': '2026-03-15', 'member_id': 'M0001', 'field': 'street', 'new_value': 'New St'}
    ]
    today = date(2026, 12, 31)
    members, audit, rejected = apply_changes(members, changes, today)
    assert members[0]['street'] == 'New St'


def test_apply_left_change():
    """R-10: left field sets the leaving date"""
    members = [{'member_id': 'M0001', 'status': 'regular', 'first_name': 'Hans', 'last_name': 'Müller',
                'birth_date': '1990-01-01', 'street': '', 'zip': '', 'city': '',
                'email': '', 'iban': '', 'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    changes = [
        {'change_id': '1', 'date': '2026-06-30', 'member_id': 'M0001', 'field': 'left', 'new_value': '2026-06-30'}
    ]
    today = date(2026, 12, 31)
    members, audit, rejected = apply_changes(members, changes, today)
    assert members[0]['left'] == '2026-06-30'


def test_apply_clear_field():
    """R-10: Empty new_value clears the field"""
    members = [{'member_id': 'M0001', 'status': 'regular', 'first_name': 'Hans', 'last_name': 'Müller',
                'birth_date': '1990-01-01', 'street': '', 'zip': '', 'city': '',
                'email': 'test@example.ch', 'iban': '', 'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    changes = [
        {'change_id': '1', 'date': '2026-03-15', 'member_id': 'M0001', 'field': 'email', 'new_value': ''}
    ]
    today = date(2026, 12, 31)
    members, audit, rejected = apply_changes(members, changes, today)
    assert members[0]['email'] == ''


def test_changes_sorted_by_date_then_id():
    """R-10: Changes are applied in order of date, then change_id"""
    members = [{'member_id': 'M0001', 'status': 'regular', 'first_name': 'Hans', 'last_name': 'Müller',
                'birth_date': '1990-01-01', 'street': '', 'zip': '', 'city': '',
                'email': '', 'iban': '', 'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    changes = [
        {'change_id': '2', 'date': '2026-03-15', 'member_id': 'M0001', 'field': 'status', 'new_value': 'student'},
        {'change_id': '1', 'date': '2026-03-15', 'member_id': 'M0001', 'field': 'status', 'new_value': 'pensioner'}
    ]
    today = date(2026, 12, 31)
    members, audit, rejected = apply_changes(members, changes, today)
    # Changes sorted by (date, change_id): id=1 first, then id=2
    # Final status is 'student' (from id=2)
    assert members[0]['status'] == 'student'
    # audit records are in order of processing: first pensioner (id=1), then student (id=2)
    assert len(audit) == 2
    assert audit[0]['change_id'] == '1'
    assert audit[0]['new_value'] == 'pensioner'
    assert audit[1]['change_id'] == '2'
    assert audit[1]['new_value'] == 'student'
