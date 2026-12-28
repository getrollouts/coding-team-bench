"""Development tests for T03: generate_members_current"""

from clubadmin.members import generate_members_current


def test_basic_no_deleted():
    """Test with no deleted members - should return members as-is, sorted."""
    members = [
        {"member_id": "M0002", "first_name": "Maria", "last_name": "Muster", "birth_date": "1992-08-20", "street": "Hauptstrasse 1", "zip": "8000", "city": "Zürich", "email": "maria@example.ch", "iban": "CH93...", "family_id": "F001", "status": "regular", "joined": "2020-01-15", "left": ""},
        {"member_id": "M0001", "first_name": "Hans", "last_name": "Muster", "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "8000", "city": "Zürich", "email": "hans@example.ch", "iban": "CH93...", "family_id": "F001", "status": "regular", "joined": "2020-01-15", "left": ""},
    ]
    result = generate_members_current(members, [])
    assert len(result) == 2
    assert result[0]["member_id"] == "M0001"
    assert result[1]["member_id"] == "M0002"
    assert result[0]["first_name"] == "Hans"


def test_with_deleted_member():
    """Test with a deleted member - should anonymise it.
    Per R-91: first_name='deleted', last_name/street/zip/city/email/iban empty.
    birth_date is NOT in the R-91 deletion list, so it is preserved."""
    members = [
        {"member_id": "M0001", "first_name": "Hans", "last_name": "Muster", "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "8000", "city": "Zürich", "email": "hans@example.ch", "iban": "CH93...", "family_id": "F001", "status": "regular", "joined": "2020-01-15", "left": ""},
        {"member_id": "M0002", "first_name": "Maria", "last_name": "Muster", "birth_date": "1992-08-20", "street": "Hauptstrasse 1", "zip": "8000", "city": "Zürich", "email": "maria@example.ch", "iban": "CH93...", "family_id": "F001", "status": "regular", "joined": "2020-01-15", "left": ""},
    ]
    deleted = ["M0002"]
    result = generate_members_current(members, deleted)

    # M0001 should be unchanged
    assert result[0]["member_id"] == "M0001"
    assert result[0]["first_name"] == "Hans"

    # M0002 should be anonymised
    assert result[1]["member_id"] == "M0002"
    assert result[1]["first_name"] == "deleted"
    assert result[1]["last_name"] == ""
    # birth_date is preserved per R-91 (not in the empty fields list)
    assert result[1]["birth_date"] == "1992-08-20"
    assert result[1]["street"] == ""
    assert result[1]["zip"] == ""
    assert result[1]["city"] == ""
    assert result[1]["email"] == ""
    assert result[1]["iban"] == ""


def test_all_deleted():
    """Test when all members are deleted."""
    members = [
        {"member_id": "M0001", "first_name": "Hans", "last_name": "Muster", "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "8000", "city": "Zürich", "email": "hans@example.ch", "iban": "CH93...", "family_id": "F001", "status": "regular", "joined": "2020-01-15", "left": ""},
    ]
    result = generate_members_current(members, ["M0001"])
    assert len(result) == 1
    assert result[0]["first_name"] == "deleted"
    assert result[0]["last_name"] == ""
    assert result[0]["birth_date"] == "1990-05-15"


def test_empty_input():
    """Test with empty members list."""
    result = generate_members_current([], [])
    assert result == []


def test_member_id_stays():
    """Test that member_id is preserved for deleted members."""
    members = [{"member_id": "M9999", "first_name": "Test", "last_name": "User", "birth_date": "1990-01-01", "street": "Street 1", "zip": "1234", "city": "City", "email": "test@example.ch", "iban": "CH93...", "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""}]
    result = generate_members_current(members, ["M9999"])
    assert result[0]["member_id"] == "M9999"
    assert result[0]["family_id"] == "F001"
    assert result[0]["status"] == "regular"


if __name__ == "__main__":
    test_basic_no_deleted()
    print("PASS: test_basic_no_deleted")
    test_with_deleted_member()
    print("PASS: test_with_deleted_member")
    test_all_deleted()
    print("PASS: test_all_deleted")
    test_empty_input()
    print("PASS: test_empty_input")
    test_member_id_stays()
    print("PASS: test_member_id_stays")
    print("All tests passed!")
