#!/usr/bin/env python3
"""Tests for ticket T04: Members current output (F-01).

Tests for write_members_current() in clubadmin.output.
Derived from CLIENT_SPEC.md rules R-02 and R-03, and F-01.

R-02: Sorted by member_id ascending.
R-03: Member id format M followed by 4 digits; comparisons are exact.
F-01: members_current.csv - all columns of members.csv as of today,
after applying changes, for all members including former members.
Deleted members (R-91) are anonymised: first_name=deleted, other PII fields empty.
"""
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_t04_write_members_current_basic():
    """Test that write_members_current returns a DataFrame with correct columns."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    deleted_members = []

    result = write_members_current(members_df, deleted_members)

    assert isinstance(result, pd.DataFrame)
    expected_columns = ["member_id", "first_name", "last_name", "birth_date",
                        "street", "zip", "city", "email", "iban",
                        "family_id", "status", "joined", "left"]
    assert list(result.columns) == expected_columns


def test_t04_write_members_current_sorted_by_member_id():
    """Test R-02: output is sorted by member_id ascending."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0003",
        "first_name": "Charlie",
        "last_name": "Weiss",
        "birth_date": "1980-01-01",
        "street": "Strasse 3",
        "zip": "4000",
        "city": "Basel",
        "email": "charlie@example.ch",
        "iban": "CH9300762011623852959",
        "family_id": "",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }, {
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }, {
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "street": "Strasse 2",
        "zip": "4000",
        "city": "Basel",
        "email": "bob@example.ch",
        "iban": "CH9300762011623852958",
        "family_id": "F001",
        "status": "student",
        "joined": "2023-09-01",
        "left": "",
    }])
    deleted_members = []

    result = write_members_current(members_df, deleted_members)

    # R-02: sorted by member_id ascending
    member_ids = result["member_id"].tolist()
    assert member_ids == ["M0001", "M0002", "M0003"]


def test_t04_write_members_current_member_id_format():
    """Test R-03: member_id format is M followed by 4 digits."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0042",
        "first_name": "Test",
        "last_name": "Person",
        "birth_date": "1990-01-01",
        "street": "Test Strasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "test@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    deleted_members = []

    result = write_members_current(members_df, deleted_members)

    # R-03: member_id format M followed by 4 digits
    for mid in result["member_id"].tolist():
        assert len(mid) == 5
        assert mid[0] == "M"
        assert mid[1:].isdigit()


def test_t04_deleted_member_anonymised_first_name():
    """Test that deleted members have first_name='deleted'."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    deleted_members = [{
        "request_id": "R001",
        "member_id": "M0002",
        "date": "2026-04-01",
    }]

    result = write_members_current(members_df, deleted_members)

    deleted_row = result[result["member_id"] == "M0002"]
    assert len(deleted_row) == 1
    assert deleted_row["first_name"].iloc[0] == "deleted"


def test_t04_deleted_member_pii_empty():
    """Test that deleted members have PII fields empty."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    deleted_members = [{
        "request_id": "R001",
        "member_id": "M0002",
        "date": "2026-04-01",
    }]

    result = write_members_current(members_df, deleted_members)

    deleted_row = result[result["member_id"] == "M0002"].iloc[0]

    # PII fields should be empty
    assert deleted_row["last_name"] == ""
    assert deleted_row["street"] == ""
    assert deleted_row["zip"] == ""
    assert deleted_row["city"] == ""
    assert deleted_row["email"] == ""
    assert deleted_row["iban"] == ""
    # Also family_id, status, joined, left should be empty
    assert deleted_row["family_id"] == ""
    assert deleted_row["status"] == ""
    assert deleted_row["joined"] == ""
    assert deleted_row["left"] == ""


def test_t04_deleted_member_sorted_with_active():
    """Test that deleted members are included and sorted by member_id."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0003",
        "first_name": "Charlie",
        "last_name": "Weiss",
        "birth_date": "1980-01-01",
        "street": "Strasse 3",
        "zip": "4000",
        "city": "Basel",
        "email": "charlie@example.ch",
        "iban": "CH9300762011623852959",
        "family_id": "",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    deleted_members = [{
        "request_id": "R001",
        "member_id": "M0001",
        "date": "2026-04-01",
    }]

    result = write_members_current(members_df, deleted_members)

    member_ids = result["member_id"].tolist()
    assert "M0001" in member_ids
    assert "M0003" in member_ids
    # R-02: sorted by member_id ascending
    assert member_ids == ["M0001", "M0003"]


def test_t04_active_member_not_anonymised():
    """Test that active members keep their data."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    deleted_members = []

    result = write_members_current(members_df, deleted_members)

    active_row = result[result["member_id"] == "M0001"].iloc[0]
    assert active_row["first_name"] == "Alice"
    assert active_row["last_name"] == "Schmid"
    assert active_row["birth_date"] == "1990-05-15"
    assert active_row["street"] == "Hauptstrasse 1"
    assert active_row["zip"] == "4000"
    assert active_row["city"] == "Basel"
    assert active_row["email"] == "alice@example.ch"
    assert active_row["iban"] == "CH9300762011623852957"
    assert active_row["family_id"] == "F001"
    assert active_row["status"] == "regular"
    assert active_row["joined"] == "2020-01-01"
    assert active_row["left"] == ""


def test_t04_multiple_deleted_members():
    """Test with multiple deleted members."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "street": "Strasse 2",
        "zip": "4000",
        "city": "Basel",
        "email": "bob@example.ch",
        "iban": "CH9300762011623852958",
        "family_id": "F001",
        "status": "student",
        "joined": "2023-09-01",
        "left": "",
    }])
    deleted_members = [{
        "request_id": "R001",
        "member_id": "M0001",
        "date": "2026-03-01",
    }, {
        "request_id": "R002",
        "member_id": "M0003",
        "date": "2026-04-01",
    }]

    result = write_members_current(members_df, deleted_members)

    member_ids = result["member_id"].tolist()
    # R-02: sorted by member_id ascending
    assert member_ids == ["M0001", "M0002", "M0003"]

    # Check all deleted members have first_name='deleted'
    for mid in ["M0001", "M0003"]:
        row = result[result["member_id"] == mid].iloc[0]
        assert row["first_name"] == "deleted"
        assert row["last_name"] == ""
        assert row["email"] == ""

    # Check active member is not affected
    bob_row = result[result["member_id"] == "M0002"].iloc[0]
    assert bob_row["first_name"] == "Bob"
    assert bob_row["last_name"] == "Meyer"


def test_t04_no_deleted_members():
    """Test with no deleted members - all members should be included as-is."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "street": "Strasse 2",
        "zip": "4000",
        "city": "Basel",
        "email": "bob@example.ch",
        "iban": "CH9300762011623852958",
        "family_id": "F001",
        "status": "student",
        "joined": "2023-09-01",
        "left": "",
    }, {
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    deleted_members = []

    result = write_members_current(members_df, deleted_members)

    member_ids = result["member_id"].tolist()
    # R-02: sorted by member_id ascending
    assert member_ids == ["M0001", "M0002"]
    # No member should have first_name='deleted'
    assert "deleted" not in result["first_name"].tolist()


def test_t04_fixture_data():
    """Test using the fixture data from tests/fixtures/output.py."""
    from clubadmin.output import write_members_current
    from tests.fixtures.output import members_after_changes, deleted_members, expected_members_current

    result = write_members_current(members_after_changes, deleted_members)

    # Check sorting (R-02)
    member_ids = result["member_id"].tolist()
    expected_ids = expected_members_current["member_id"].tolist()
    assert member_ids == expected_ids

    # Check that deleted member (M0003) is anonymised
    deleted_row = result[result["member_id"] == "M0003"].iloc[0]
    assert deleted_row["first_name"] == "deleted"
    assert deleted_row["last_name"] == ""
    assert deleted_row["email"] == ""
    assert deleted_row["iban"] == ""

    # Check active members are unchanged
    alice_row = result[result["member_id"] == "M0001"].iloc[0]
    assert alice_row["first_name"] == "Alice"
    assert alice_row["last_name"] == "Schmid"


def test_t04_empty_members():
    """Test with empty members DataFrame."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame(columns=["member_id", "first_name", "last_name",
                                        "birth_date", "street", "zip", "city",
                                        "email", "iban", "family_id",
                                        "status", "joined", "left"])
    deleted_members = []

    result = write_members_current(members_df, deleted_members)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_t04_only_deleted_members():
    """Test with no active members, only deleted members."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame(columns=["member_id", "first_name", "last_name",
                                        "birth_date", "street", "zip", "city",
                                        "email", "iban", "family_id",
                                        "status", "joined", "left"])
    deleted_members = [{
        "request_id": "R001",
        "member_id": "M0001",
        "date": "2026-03-01",
    }]

    result = write_members_current(members_df, deleted_members)

    member_ids = result["member_id"].tolist()
    assert member_ids == ["M0001"]
    row = result.iloc[0]
    assert row["first_name"] == "deleted"


def test_t04_all_columns_present():
    """Test that all columns of members.csv are present in the output."""
    from clubadmin.output import write_members_current

    members_df = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    deleted_members = []

    result = write_members_current(members_df, deleted_members)

    expected_columns = ["member_id", "first_name", "last_name", "birth_date",
                        "street", "zip", "city", "email", "iban",
                        "family_id", "status", "joined", "left"]
    assert list(result.columns) == expected_columns
