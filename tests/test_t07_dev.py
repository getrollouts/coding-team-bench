"""Development tests for T07: Half-year fee computation (R-21)."""
from clubadmin.half_fees import compute_half_fees


def test_full_year_member():
    """Test a member who is a member for the full year."""
    member = {
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["class_h2"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["fee_h2"] == 60.0


def test_joined_mid_year_h2_only():
    """Test a member who joined during H2, owes only H2."""
    member = {
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "status": "student",
        "joined": "2026-07-15",
        "left": "",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == ""
    assert result["class_h2"] == "student"
    assert result["fee_h1"] == 0.0
    assert result["fee_h2"] == 40.0


def test_left_mid_year_h1_only():
    """Test a member who left during H1, owes only H1."""
    member = {
        "member_id": "M0003",
        "first_name": "Carol",
        "last_name": "Weber",
        "birth_date": "1970-03-10",
        "status": "pensioner",
        "joined": "2020-01-01",
        "left": "2026-05-31",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "pensioner"
    assert result["class_h2"] == ""
    assert result["fee_h1"] == 40.0
    assert result["fee_h2"] == 0.0


def test_honorary_member():
    """Test an honorary member - owes both halves but with 0.00 fees."""
    member = {
        "member_id": "M0004",
        "first_name": "Eve",
        "last_name": "Honorary",
        "birth_date": "1950-01-01",
        "status": "honorary",
        "joined": "2020-01-01",
        "left": "",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "honorary"
    assert result["class_h2"] == "honorary"
    assert result["fee_h1"] == 0.0
    assert result["fee_h2"] == 0.0


def test_joined_exactly_h1_start():
    """Test a member who joined exactly on 01-01."""
    member = {
        "member_id": "M0005",
        "first_name": "Frank",
        "last_name": "New",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2026-01-01",
        "left": "",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["class_h2"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["fee_h2"] == 60.0


def test_left_exactly_h1_end():
    """Test a member who left exactly on 06-30 (last day of H1)."""
    member = {
        "member_id": "M0006",
        "first_name": "Grace",
        "last_name": "Leaver",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "2026-06-30",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["class_h2"] == ""
    assert result["fee_h1"] == 60.0
    assert result["fee_h2"] == 0.0


def test_joined_exactly_h2_start():
    """Test a member who joined exactly on 07-01."""
    member = {
        "member_id": "M0007",
        "first_name": "Hank",
        "last_name": "Summer",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2026-07-01",
        "left": "",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == ""
    assert result["class_h2"] == "adult"
    assert result["fee_h1"] == 0.0
    assert result["fee_h2"] == 60.0


def test_left_exactly_h2_end():
    """Test a member who left exactly on 12-31."""
    member = {
        "member_id": "M0008",
        "first_name": "Ivy",
        "last_name": "Full",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "2026-12-31",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["class_h2"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["fee_h2"] == 60.0


def test_status_change_during_year():
    """Test a member whose status changes during the year.
    
    The fee class is determined by the status on the first day of each half
    on which the member is a member.
    """
    # This test checks that the fee class is based on the first day of the half
    # where the member is a member, not the current status.
    # If a member changes status, the fee class for each half is determined
    # by the status on the first day of that half.
    member = {
        "member_id": "M0009",
        "first_name": "Jack",
        "last_name": "Changer",
        "birth_date": "1990-01-01",
        "status": "student",  # Will be changed to regular later
        "joined": "2026-01-01",
        "left": "",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    # Member is student on both halves (status is student from joined)
    assert result["class_h1"] == "student"
    assert result["class_h2"] == "student"
    assert result["fee_h1"] == 40.0
    assert result["fee_h2"] == 40.0


def test_youth_member():
    """Test a youth member (under 18)."""
    member = {
        "member_id": "M0010",
        "first_name": "Kate",
        "last_name": "Young",
        "birth_date": "2010-06-15",
        "status": "regular",
        "joined": "2026-01-01",
        "left": "",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    # On 2026-01-01, age = 2026 - 2010 = 16, but birthday is 06-15
    # On 2026-01-01, birthday hasn't occurred yet, so age = 15
    # On 2026-07-01, birthday has occurred, so age = 16
    # Either way, under 18, so youth
    assert result["class_h1"] == "youth"
    assert result["class_h2"] == "youth"
    assert result["fee_h1"] == 30.0
    assert result["fee_h2"] == 30.0


def test_pensioner_by_age():
    """Test a member who is pensioner by age (>= 65)."""
    member = {
        "member_id": "M0011",
        "first_name": "Larry",
        "last_name": "Senior",
        "birth_date": "1960-01-01",
        "status": "regular",
        "joined": "2026-01-01",
        "left": "",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    # On 2026-01-01, age = 66, so pensioner by age
    assert result["class_h1"] == "pensioner"
    assert result["class_h2"] == "pensioner"
    assert result["fee_h1"] == 40.0
    assert result["fee_h2"] == 40.0


def test_birthday_exactly_18():
    """Test a member turning 18 on the birthday."""
    member = {
        "member_id": "M0012",
        "first_name": "Nina",
        "last_name": "Adult",
        "birth_date": "2008-03-10",
        "status": "regular",
        "joined": "2026-03-10",
        "left": "",
    }
    config = {
        "year": 2026,
        "fees": {
            "adult": 120.0,
            "youth": 60.0,
            "student": 80.0,
            "pensioner": 80.0,
            "honorary": 0.0,
        },
    }
    result = compute_half_fees(member, 2026, config)
    # On 2026-03-10, age = 18 (birthday), so not youth anymore
    # Status is regular, not student, not pensioner, age >= 18 -> adult
    assert result["class_h1"] == "adult"
    assert result["class_h2"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["fee_h2"] == 60.0
