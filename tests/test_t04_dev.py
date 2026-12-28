"""Development tests for T04: write_members_current.

These tests verify the implementation of F-01: members_current.csv output.
Derived from CLIENT_SPEC.md (F-01, R-91, R-02, R-03).
"""
import pandas as pd
from clubadmin.output import write_members_current


def test_write_members_current_empty():
    """Test with empty members DataFrame and no deleted members."""
    result = write_members_current(pd.DataFrame(), [])
    assert list(result.columns) == [
        "member_id", "first_name", "last_name", "birth_date",
        "street", "zip", "city", "email", "iban", "family_id",
        "status", "joined", "left"
    ]
    assert len(result) == 0


def test_write_members_current_with_deleted():
    """Test that deleted members are anonymised."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-01-01", "street": "Main St", "zip": "1234",
        "city": "City", "email": "a@b.com", "iban": "CH123",
        "family_id": "F1", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    deleted = [{"request_id": "R001", "member_id": "M0001", "date": "2026-02-01"}]
    result = write_members_current(members, deleted)
    assert len(result) == 1
    assert result.iloc[0]["first_name"] == "deleted"
    assert result.iloc[0]["last_name"] == ""
    assert result.iloc[0]["street"] == ""
    assert result.iloc[0]["zip"] == ""
    assert result.iloc[0]["city"] == ""
    assert result.iloc[0]["email"] == ""
    assert result.iloc[0]["iban"] == ""
    assert result.iloc[0]["family_id"] == ""
    assert result.iloc[0]["status"] == ""
    assert result.iloc[0]["joined"] == ""
    assert result.iloc[0]["left"] == ""


def test_write_members_current_deleted_not_in_members():
    """Test that deleted members not in members_df are added."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-01-01", "street": "Main St", "zip": "1234",
        "city": "City", "email": "a@b.com", "iban": "CH123",
        "family_id": "F1", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    deleted = [{"request_id": "R001", "member_id": "M0002", "date": "2026-02-01"}]
    result = write_members_current(members, deleted)
    assert len(result) == 2
    # M0002 should be anonymised
    m0002 = result[result["member_id"] == "M0002"].iloc[0]
    assert m0002["first_name"] == "deleted"
    assert m0002["last_name"] == ""


def test_write_members_current_sorted():
    """Test that output is sorted by member_id ascending (R-02)."""
    members = pd.DataFrame([
        {"member_id": "M0010", "first_name": "A", "last_name": "B", "birth_date": "", "street": "", "zip": "", "city": "", "email": "", "iban": "", "family_id": "", "status": "", "joined": "", "left": ""},
        {"member_id": "M0002", "first_name": "C", "last_name": "D", "birth_date": "", "street": "", "zip": "", "city": "", "email": "", "iban": "", "family_id": "", "status": "", "joined": "", "left": ""},
        {"member_id": "M0001", "first_name": "E", "last_name": "F", "birth_date": "", "street": "", "zip": "", "city": "", "email": "", "iban": "", "family_id": "", "status": "", "joined": "", "left": ""},
    ])
    result = write_members_current(members, [])
    assert result["member_id"].tolist() == ["M0001", "M0002", "M0010"]


def test_write_members_current_mixed():
    """Test with both existing members and deleted members."""
    members = pd.DataFrame([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid", "birth_date": "1990-01-01", "street": "Main St", "zip": "1234", "city": "City", "email": "a@b.com", "iban": "CH123", "family_id": "F1", "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0003", "first_name": "Charlie", "last_name": "Brown", "birth_date": "1995-06-15", "street": "Oak Ave", "zip": "5678", "city": "Town", "email": "c@d.com", "iban": "CH456", "family_id": "F2", "status": "student", "joined": "2023-09-01", "left": ""},
    ])
    deleted = [
        {"request_id": "R001", "member_id": "M0002", "date": "2026-01-01"},
        {"request_id": "R002", "member_id": "M0003", "date": "2026-02-01"},
    ]
    result = write_members_current(members, deleted)
    assert len(result) == 3
    # M0001 should be unchanged
    assert result[result["member_id"] == "M0001"].iloc[0]["first_name"] == "Alice"
    # M0002 should be anonymised (not in members)
    assert result[result["member_id"] == "M0002"].iloc[0]["first_name"] == "deleted"
    # M0003 should be anonymised (in members)
    assert result[result["member_id"] == "M0003"].iloc[0]["first_name"] == "deleted"
    # Sorted
    assert result["member_id"].tolist() == ["M0001", "M0002", "M0003"]
