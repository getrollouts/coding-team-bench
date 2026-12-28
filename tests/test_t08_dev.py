"""Development tests for T08 (fees.py).

Tests for R-22 (discounts) and R-23 (family cap).
"""
import pandas as pd
from clubadmin.fees import compute_fees


def test_discount_applied():
    """Test that discount is applied correctly (R-22)."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1980-01-01", "family_id": "F001",
        "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    config = {"fees": {"adult": 120}, "family_cap": 999999}
    discounts = pd.DataFrame([{
        "member_id": "M0001", "year": 2026, "percent": 20
    }])
    
    result = compute_fees(members, 2026, config, discounts)
    
    # Adult annual fee = 120, half = 60. Owes H1 and H2 = 120 total.
    # 20% discount = 24.00
    # fee = 120 - 24 = 96
    assert len(result) == 1
    assert result.iloc[0]["discount"] == "24.00"
    assert result.iloc[0]["fee"] == "96.00"


def test_discount_rounded_half_up():
    """Test that discount is rounded half-up (R-01)."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1980-01-01", "family_id": "F001",
        "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    config = {"fees": {"adult": 100}, "family_cap": 999999}
    discounts = pd.DataFrame([{
        "member_id": "M0001", "year": 2026, "percent": 33.33
    }])
    
    result = compute_fees(members, 2026, config, discounts)
    
    # Adult annual fee = 100, half = 50. Owes H1 and H2 = 100 total.
    # 33.33% of 100 = 33.33
    assert result.iloc[0]["discount"] == "33.33"
    assert result.iloc[0]["fee"] == "66.67"


def test_family_cap_single_member():
    """Test family cap doesn't apply when total is under cap."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1980-01-01", "family_id": "F001",
        "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    config = {"fees": {"adult": 120}, "family_cap": 200}
    
    result = compute_fees(members, 2026, config)
    
    # Adult annual fee = 120, under cap of 200
    assert result.iloc[0]["family_reduction"] == "0.00"
    assert result.iloc[0]["fee"] == "120.00"


def test_family_cap_reduction():
    """Test family cap reduces from youngest first (R-23)."""
    members = pd.DataFrame([
        {"member_id": "M0001", "first_name": "Parent", "last_name": "Doe",
         "birth_date": "1970-06-15", "family_id": "F001",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Child", "last_name": "Doe",
         "birth_date": "2010-03-01", "family_id": "F001",
         "status": "youth", "joined": "2020-01-01", "left": ""}
    ])
    config = {"fees": {"adult": 120, "youth": 60}, "family_cap": 100}
    
    result = compute_fees(members, 2026, config)
    
    # Parent (1970): age 55 on 2026-01-01 -> adult, fee = 120
    # Child (2010): age 15 -> youth, fee = 60
    # Total = 180, cap = 100, excess = 80
    # Youngest is Child (2010), reduce from 60 to 0, excess = 20
    # Then reduce Parent from 120 to 100, reduction = 20
    child_row = result[result["member_id"] == "M0002"].iloc[0]
    parent_row = result[result["member_id"] == "M0001"].iloc[0]
    
    assert child_row["family_reduction"] == "60.00"
    assert child_row["fee"] == "0.00"
    assert parent_row["family_reduction"] == "20.00"
    assert parent_row["fee"] == "100.00"


def test_honorary_included():
    """Test honorary members are included with 0.00 fees."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Honorary", "last_name": "Person",
        "birth_date": "1950-01-01", "family_id": "",
        "status": "honorary", "joined": "2020-01-01", "left": ""
    }])
    config = {"fees": {"adult": 120}, "family_cap": 999999}
    
    result = compute_fees(members, 2026, config)
    
    assert len(result) == 1
    assert result.iloc[0]["member_id"] == "M0001"
    assert result.iloc[0]["fee_h1"] == "0.00"
    assert result.iloc[0]["fee_h2"] == "0.00"
    assert result.iloc[0]["fee"] == "0.00"


def test_no_discount_when_none():
    """Test that no discount column causes no discount."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1980-01-01", "family_id": "F001",
        "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    config = {"fees": {"adult": 120}, "family_cap": 999999}
    
    result = compute_fees(members, 2026, config)
    
    assert result.iloc[0]["discount"] == "0.00"
    assert result.iloc[0]["fee"] == "120.00"


def test_sorted_by_member_id():
    """Test output is sorted by member_id (R-02)."""
    members = pd.DataFrame([
        {"member_id": "M0003", "first_name": "C", "last_name": "Person",
         "birth_date": "1980-01-01", "family_id": "F003",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0001", "first_name": "A", "last_name": "Person",
         "birth_date": "1980-01-01", "family_id": "F001",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "B", "last_name": "Person",
         "birth_date": "1980-01-01", "family_id": "F002",
         "status": "regular", "joined": "2020-01-01", "left": ""}
    ])
    config = {"fees": {"adult": 120}, "family_cap": 999999}
    
    result = compute_fees(members, 2026, config)
    
    assert list(result["member_id"]) == ["M0001", "M0002", "M0003"]


def test_member_leaving_before_h2():
    """Test member who left before H2 only owes H1."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1980-01-01", "family_id": "F001",
        "status": "regular", "joined": "2020-01-01", "left": "2026-03-15"
    }])
    config = {"fees": {"adult": 120}, "family_cap": 999999}
    
    result = compute_fees(members, 2026, config)
    
    assert len(result) == 1
    assert result.iloc[0]["fee_h1"] == "60.00"
    assert result.iloc[0]["fee_h2"] == "0.00"
    assert result.iloc[0]["fee"] == "60.00"


def test_member_joining_after_h1():
    """Test member who joined after H1 only owes H2."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1980-01-01", "family_id": "F001",
        "status": "regular", "joined": "2026-08-01", "left": ""
    }])
    config = {"fees": {"adult": 120}, "family_cap": 999999}
    
    result = compute_fees(members, 2026, config)
    
    assert len(result) == 1
    assert result.iloc[0]["fee_h1"] == "0.00"
    assert result.iloc[0]["fee_h2"] == "60.00"
    assert result.iloc[0]["fee"] == "60.00"


if __name__ == "__main__":
    test_discount_applied()
    test_discount_rounded_half_up()
    test_family_cap_single_member()
    test_family_cap_reduction()
    test_honorary_included()
    test_no_discount_when_none()
    test_sorted_by_member_id()
    test_member_leaving_before_h2()
    test_member_joining_after_h1()
    print("All development tests passed!")
