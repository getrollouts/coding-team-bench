"""Tests for ticket T03: Produce members_current.csv (F-01) with anonymised deleted members.

Rules covered:
  R-02: Sorting - rows sorted by member_id ascending
  R-11: Normalised names for comparison
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import generate_members_current


def test_r02_single_member_sorted():
    """R-02: A single member is returned sorted by member_id."""
    members = [
        {
            "member_id": "M0005",
            "first_name": "Urs",
            "last_name": "Müller",
            "birth_date": "1955-01-01",
            "street": "Seestrasse 10",
            "zip": "8000",
            "city": "Zürich",
            "email": "urs.mueller@example.ch",
            "iban": "CH9300762011623852959",
            "family_id": "",
            "status": "honorary",
            "joined": "2000-01-01",
            "left": ""
        }
    ]
    result = generate_members_current(members, [])
    assert len(result) == 1
    assert result[0]["member_id"] == "M0005"


def test_r02_multiple_members_sorted_ascending():
    """R-02: Members are sorted by member_id ascending."""
    members = [
        {
            "member_id": "M0003",
            "first_name": "Peter",
            "last_name": "Schmidt",
            "birth_date": "2010-03-10",
            "street": "Bahnhofstrasse 5",
            "zip": "8000",
            "city": "Zürich",
            "email": "peter.schmidt@example.ch",
            "iban": "",
            "family_id": "",
            "status": "regular",
            "joined": "2020-06-01",
            "left": ""
        },
        {
            "member_id": "M0001",
            "first_name": "Hans",
            "last_name": "Muster",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "hans.muster@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "F001",
            "status": "regular",
            "joined": "2020-01-15",
            "left": ""
        },
        {
            "member_id": "M0002",
            "first_name": "Maria",
            "last_name": "Muster",
            "birth_date": "1992-08-20",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "maria.muster@example.ch",
            "iban": "CH9300762011623852958",
            "family_id": "F001",
            "status": "student",
            "joined": "2020-01-15",
            "left": ""
        }
    ]
    result = generate_members_current(members, [])
    assert len(result) == 3
    assert result[0]["member_id"] == "M0001"
    assert result[1]["member_id"] == "M0002"
    assert result[2]["member_id"] == "M0003"


def test_r02_members_with_deleted_sorted():
    """R-02: Deleted members are included and sorted by member_id ascending."""
    members = [
        {
            "member_id": "M0001",
            "first_name": "Hans",
            "last_name": "Muster",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "hans.muster@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "F001",
            "status": "regular",
            "joined": "2020-01-15",
            "left": ""
        },
        {
            "member_id": "M0002",
            "first_name": "Maria",
            "last_name": "Muster",
            "birth_date": "1992-08-20",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "maria.muster@example.ch",
            "iban": "CH9300762011623852958",
            "family_id": "F001",
            "status": "student",
            "joined": "2020-01-15",
            "left": "2026-06-30"
        }
    ]
    deleted = ["M0002"]
    result = generate_members_current(members, deleted)
    assert len(result) == 2
    assert result[0]["member_id"] == "M0001"
    assert result[1]["member_id"] == "M0002"


def test_r02_empty_list():
    """R-02: An empty members list returns an empty list."""
    result = generate_members_current([], [])
    assert result == []


def test_r11_normalised_names_in_output():
    """R-11: Members with special characters (ä, ö, ü, ß, accents) are kept in the output.
    Normalised names are used for comparison, but the original names are preserved in the output."""
    members = [
        {
            "member_id": "M0001",
            "first_name": "Müller",
            "last_name": "Schäfer",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "mueller@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "",
            "status": "regular",
            "joined": "2020-01-15",
            "left": ""
        }
    ]
    result = generate_members_current(members, [])
    assert len(result) == 1
    # The original names with special characters should be preserved
    assert result[0]["first_name"] == "Müller"
    assert result[0]["last_name"] == "Schäfer"


def test_r11_normalised_names_deleted_member_anonymised():
    """R-11: Deleted members have first_name='deleted' and PII fields empty.
    The anonymisation uses the normalised comparison concept: the member is identified
    and then anonymised."""
    members = [
        {
            "member_id": "M0001",
            "first_name": "Hans",
            "last_name": "Müller",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "hans.muller@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "F001",
            "status": "regular",
            "joined": "2020-01-15",
            "left": "2026-06-30"
        }
    ]
    deleted = ["M0001"]
    result = generate_members_current(members, deleted)
    assert len(result) == 1
    assert result[0]["member_id"] == "M0001"
    assert result[0]["first_name"] == "deleted"
    # PII fields should be empty
    assert result[0]["last_name"] == ""
    assert result[0]["street"] == ""
    assert result[0]["zip"] == ""
    assert result[0]["city"] == ""
    assert result[0]["email"] == ""
    assert result[0]["iban"] == ""
    # Other fields should be preserved
    assert result[0]["birth_date"] == "1990-05-15"
    assert result[0]["family_id"] == "F001"
    assert result[0]["status"] == "regular"
    assert result[0]["joined"] == "2020-01-15"
    assert result[0]["left"] == "2026-06-30"


def test_r11_deleted_member_non_deleted_member_mixed():
    """R-11: Mix of deleted and non-deleted members. Non-deleted keep their data,
    deleted are anonymised."""
    members = [
        {
            "member_id": "M0001",
            "first_name": "Hans",
            "last_name": "Muster",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "hans.muster@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "F001",
            "status": "regular",
            "joined": "2020-01-15",
            "left": "2026-06-30"
        },
        {
            "member_id": "M0002",
            "first_name": "Maria",
            "last_name": "Schmidt",
            "birth_date": "1992-08-20",
            "street": "Bahnhofstrasse 5",
            "zip": "8000",
            "city": "Zürich",
            "email": "maria.schmidt@example.ch",
            "iban": "CH9300762011623852958",
            "family_id": "F001",
            "status": "student",
            "joined": "2020-01-15",
            "left": ""
        }
    ]
    deleted = ["M0001"]
    result = generate_members_current(members, deleted)
    assert len(result) == 2
    # M0001 should be deleted/anonymised
    assert result[0]["member_id"] == "M0001"
    assert result[0]["first_name"] == "deleted"
    assert result[0]["last_name"] == ""
    assert result[0]["street"] == ""
    assert result[0]["zip"] == ""
    assert result[0]["city"] == ""
    assert result[0]["email"] == ""
    assert result[0]["iban"] == ""
    # M0002 should be unchanged
    assert result[1]["member_id"] == "M0002"
    assert result[1]["first_name"] == "Maria"
    assert result[1]["last_name"] == "Schmidt"
    assert result[1]["email"] == "maria.schmidt@example.ch"


def test_r11_all_deleted():
    """R-11: All members are deleted, all should be anonymised."""
    members = [
        {
            "member_id": "M0001",
            "first_name": "Hans",
            "last_name": "Muster",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "hans.muster@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "F001",
            "status": "regular",
            "joined": "2020-01-15",
            "left": "2026-06-30"
        },
        {
            "member_id": "M0002",
            "first_name": "Maria",
            "last_name": "Schmidt",
            "birth_date": "1992-08-20",
            "street": "Bahnhofstrasse 5",
            "zip": "8000",
            "city": "Zürich",
            "email": "maria.schmidt@example.ch",
            "iban": "CH9300762011623852958",
            "family_id": "F001",
            "status": "student",
            "joined": "2020-01-15",
            "left": ""
        }
    ]
    deleted = ["M0001", "M0002"]
    result = generate_members_current(members, deleted)
    assert len(result) == 2
    for row in result:
        assert row["first_name"] == "deleted"
        assert row["last_name"] == ""
        assert row["street"] == ""
        assert row["zip"] == ""
        assert row["city"] == ""
        assert row["email"] == ""
        assert row["iban"] == ""


def test_r02_r11_combined_sorting_and_anonymisation():
    """R-02 and R-11 combined: Multiple members, some deleted, sorted by member_id."""
    members = [
        {
            "member_id": "M0004",
            "first_name": "Anna",
            "last_name": "Schmidt",
            "birth_date": "2010-03-10",
            "street": "Bahnhofstrasse 5",
            "zip": "8000",
            "city": "Zürich",
            "email": "anna.schmidt@example.ch",
            "iban": "",
            "family_id": "",
            "status": "regular",
            "joined": "2021-01-01",
            "left": "2026-03-01"
        },
        {
            "member_id": "M0001",
            "first_name": "Hans",
            "last_name": "Muster",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "hans.muster@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "F001",
            "status": "regular",
            "joined": "2020-01-15",
            "left": ""
        },
        {
            "member_id": "M0003",
            "first_name": "Peter",
            "last_name": "Bösch",
            "birth_date": "2010-03-10",
            "street": "Bahnhofstrasse 5",
            "zip": "8000",
            "city": "Zürich",
            "email": "peter.bosch@example.ch",
            "iban": "",
            "family_id": "",
            "status": "regular",
            "joined": "2020-06-01",
            "left": ""
        }
    ]
    deleted = ["M0004", "M0001"]
    result = generate_members_current(members, deleted)
    assert len(result) == 3
    # Sorted by member_id ascending
    assert result[0]["member_id"] == "M0001"
    assert result[1]["member_id"] == "M0003"
    assert result[2]["member_id"] == "M0004"
    # M0001 and M0004 are deleted/anonymised
    assert result[0]["first_name"] == "deleted"
    assert result[0]["email"] == ""
    assert result[2]["first_name"] == "deleted"
    assert result[2]["email"] == ""
    # M0003 is not deleted
    assert result[1]["first_name"] == "Peter"
    assert result[1]["last_name"] == "Bösch"


def test_r02_member_id_ordering():
    """R-02: Member IDs are strings starting with M followed by digits, sorted as strings."""
    members = [
        {
            "member_id": "M0010",
            "first_name": "Test",
            "last_name": "Person",
            "birth_date": "1990-01-01",
            "street": "Strasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "test@example.ch",
            "iban": "",
            "family_id": "",
            "status": "regular",
            "joined": "2020-01-01",
            "left": ""
        },
        {
            "member_id": "M0002",
            "first_name": "Test2",
            "last_name": "Person2",
            "birth_date": "1990-01-01",
            "street": "Strasse 2",
            "zip": "8000",
            "city": "Zürich",
            "email": "test2@example.ch",
            "iban": "",
            "family_id": "",
            "status": "regular",
            "joined": "2020-01-01",
            "left": ""
        },
        {
            "member_id": "M0009",
            "first_name": "Test9",
            "last_name": "Person9",
            "birth_date": "1990-01-01",
            "street": "Strasse 9",
            "zip": "8000",
            "city": "Zürich",
            "email": "test9@example.ch",
            "iban": "",
            "family_id": "",
            "status": "regular",
            "joined": "2020-01-01",
            "left": ""
        }
    ]
    result = generate_members_current(members, [])
    assert len(result) == 3
    assert result[0]["member_id"] == "M0002"
    assert result[1]["member_id"] == "M0009"
    assert result[2]["member_id"] == "M0010"


def test_r11_special_characters_in_output():
    """R-11: Members with special German characters (ä, ö, ü, ß) are included with
    their original characters in the output. Normalisation is only for comparison."""
    members = [
        {
            "member_id": "M0001",
            "first_name": "Jürgen",
            "last_name": "Müller",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "juergen.mueller@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "",
            "status": "regular",
            "joined": "2020-01-15",
            "left": ""
        },
        {
            "member_id": "M0002",
            "first_name": "René",
            "last_name": "Strauß",
            "birth_date": "1992-08-20",
            "street": "Bahnhofstrasse 5",
            "zip": "8000",
            "city": "Zürich",
            "email": "rene.strauss@example.ch",
            "iban": "CH9300762011623852958",
            "family_id": "",
            "status": "student",
            "joined": "2020-01-15",
            "left": ""
        }
    ]
    result = generate_members_current(members, [])
    assert len(result) == 2
    # Original special characters should be preserved in output
    assert result[0]["first_name"] == "Jürgen"
    assert result[0]["last_name"] == "Müller"
    assert result[1]["first_name"] == "René"
    assert result[1]["last_name"] == "Strauß"


def test_r11_non_deleted_member_preserves_all_fields():
    """R-11: A non-deleted member should have all fields preserved exactly."""
    members = [
        {
            "member_id": "M0001",
            "first_name": "Hans",
            "last_name": "Muster",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "hans.muster@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "F001",
            "status": "regular",
            "joined": "2020-01-15",
            "left": ""
        }
    ]
    result = generate_members_current(members, [])
    assert len(result) == 1
    assert result[0] == members[0]


def test_r11_empty_deleted_list():
    """R-11: An empty deleted_members list means no anonymisation."""
    members = [
        {
            "member_id": "M0001",
            "first_name": "Hans",
            "last_name": "Muster",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "8000",
            "city": "Zürich",
            "email": "hans.muster@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "F001",
            "status": "regular",
            "joined": "2020-01-15",
            "left": "2026-06-30"
        }
    ]
    result = generate_members_current(members, [])
    assert len(result) == 1
    # Should NOT be anonymised
    assert result[0]["first_name"] == "Hans"
    assert result[0]["last_name"] == "Muster"
    assert result[0]["email"] == "hans.muster@example.ch"
