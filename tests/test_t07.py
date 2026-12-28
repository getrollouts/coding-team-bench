"""Tests for ticket T07: Half-year fee computation (R-21).

Every test is a module-level function with no arguments.
Tests derive expected results from CLIENT_SPEC.md R-21 only.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.half_fees import compute_half_fees

# ---------------------------------------------------------------------------
# Fixtures used by multiple tests
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# R-21: Half-year fee computation tests
# ---------------------------------------------------------------------------

def test_r21_full_year_regular_member():
    """R-21: A member active for the whole year owes both halves.

    Member M0001 is a regular adult, joined 2020-01-01, still active.
    Class on 2026-01-01 is adult, class on 2026-07-01 is adult.
    Fee = 120/2 + 120/2 = 60 + 60 = 120.
    """
    member = {
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["class_h2"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["fee_h2"] == 60.0


def test_r21_joined_in_h2_only():
    """R-21: A member who joins on 2026-07-15 owes only H2.

    Member is not a member on any day of H1 (01-01 to 06-30).
    First day of H2 on which the member is a member is 2026-07-15.
    Status is student, so class_h2 = student, fee_h2 = 80/2 = 40.0.
    """
    member = {
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "status": "student",
        "joined": "2026-07-15",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == ""
    assert result["fee_h1"] == 0.0
    assert result["class_h2"] == "student"
    assert result["fee_h2"] == 40.0


def test_r21_left_in_h1_only():
    """R-21: A member who leaves on 2026-05-31 owes only H1.

    Member is a member on days 01-01 to 05-31 of H1, but not on H2.
    Status is pensioner, so class_h1 = pensioner, fee_h1 = 80/2 = 40.0.
    """
    member = {
        "member_id": "M0003",
        "first_name": "Carol",
        "last_name": "Weber",
        "birth_date": "1970-03-10",
        "status": "pensioner",
        "joined": "2020-01-01",
        "left": "2026-05-31",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "pensioner"
    assert result["fee_h1"] == 40.0
    assert result["class_h2"] == ""
    assert result["fee_h2"] == 0.0


def test_r21_joined_on_h1_start():
    """R-21: A member who joins on 2026-01-01 owes both halves.

    First day of H1 on which member is a member is 2026-01-01.
    Member is still active for H2.
    """
    member = {
        "member_id": "M0004",
        "first_name": "Dave",
        "last_name": "Keller",
        "birth_date": "1995-06-01",
        "status": "regular",
        "joined": "2026-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["class_h2"] == "adult"
    assert result["fee_h2"] == 60.0


def test_r21_joined_on_h2_start():
    """R-21: A member who joins on 2026-07-01 owes only H2.

    Member is not a member on any day of H1.
    First day of H2 on which member is a member is 2026-07-01.
    """
    member = {
        "member_id": "M0005",
        "first_name": "Eve",
        "last_name": "Huber",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2026-07-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == ""
    assert result["fee_h1"] == 0.0
    assert result["class_h2"] == "adult"
    assert result["fee_h2"] == 60.0


def test_r21_left_on_h2_end():
    """R-21: A member who leaves on 2026-12-31 owes both halves.

    Member is a member on the last day of H2.
    """
    member = {
        "member_id": "M0006",
        "first_name": "Frank",
        "last_name": "Bauer",
        "birth_date": "1980-01-01",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "2026-12-31",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["class_h2"] == "adult"
    assert result["fee_h2"] == 60.0


def test_r21_joined_and_left_within_h1():
    """R-21: A member who joins and leaves within H1 owes only H1.

    Member is active from 2026-03-01 to 2026-04-30 (both in H1).
    """
    member = {
        "member_id": "M0007",
        "first_name": "Grace",
        "last_name": "Wagner",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2026-03-01",
        "left": "2026-04-30",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["class_h2"] == ""
    assert result["fee_h2"] == 0.0


def test_r21_joined_and_left_within_h2():
    """R-21: A member who joins and leaves within H2 owes only H2.

    Member is active from 2026-08-01 to 2026-10-31 (both in H2).
    """
    member = {
        "member_id": "M0008",
        "first_name": "Hans",
        "last_name": "Schneider",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2026-08-01",
        "left": "2026-10-31",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == ""
    assert result["fee_h1"] == 0.0
    assert result["class_h2"] == "adult"
    assert result["fee_h2"] == 60.0


def test_r21_honorary_member():
    """R-21: An honorary member owes both halves with fee 0.

    Honorary fee is 0.0 per config.
    """
    member = {
        "member_id": "M0009",
        "first_name": "Irene",
        "last_name": "Fuchs",
        "birth_date": "1940-01-01",
        "status": "honorary",
        "joined": "2020-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "honorary"
    assert result["class_h2"] == "honorary"
    assert result["fee_h1"] == 0.0
    assert result["fee_h2"] == 0.0


def test_r21_youth_becomes_adult_during_h1():
    """R-21: A member who turns 18 during H1.

    Member born 2008-03-10. On 2026-03-10 they turn 18.
    H1 is 01-01 to 06-30. First day of H1 on which member is a member
    is 2026-01-01. On 2026-01-01, the member is 17 (born 2008-03-10,
    so on 2026-01-01 they are still 17).
    Class on 2026-01-01: youth (age < 18).
    Class on 2026-07-01: adult (age 18, regular status).
    """
    member = {
        "member_id": "M0010",
        "first_name": "Julia",
        "last_name": "Lang",
        "birth_date": "2008-03-10",
        "status": "regular",
        "joined": "2026-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "youth"
    assert result["fee_h1"] == 30.0  # youth fee 60 / 2
    assert result["class_h2"] == "adult"
    assert result["fee_h2"] == 60.0  # adult fee 120 / 2


def test_r21_pensioner_becomes_adult():
    """R-21: A pensioner member who turns 65 during the year.

    Member born 1961-01-01, status pensioner.
    On 2026-01-01, age = 65. Per R-20: pensioner if status is pensioner
    OR age >= 65. So class is pensioner on 2026-01-01.
    On 2026-07-01, still pensioner status, age = 65.
    """
    member = {
        "member_id": "M0011",
        "first_name": "Karl",
        "last_name": "Moser",
        "birth_date": "1961-01-01",
        "status": "pensioner",
        "joined": "2020-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "pensioner"
    assert result["fee_h1"] == 40.0  # pensioner fee 80 / 2
    assert result["class_h2"] == "pensioner"
    assert result["fee_h2"] == 40.0


def test_r21_student_youth():
    """R-21: A student member who is also youth (< 18).

    Per R-20: honorary first, then youth if < 18, then student.
    So youth takes precedence over student.
    """
    member = {
        "member_id": "M0012",
        "first_name": "Lena",
        "last_name": "Zimmer",
        "birth_date": "2010-06-15",
        "status": "student",
        "joined": "2026-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    # On 2026-01-01, age = 15 (youth). Status is student but youth > student.
    assert result["class_h1"] == "youth"
    assert result["fee_h1"] == 30.0  # youth fee 60 / 2
    # On 2026-07-01, age = 16 (youth). Still youth.
    assert result["class_h2"] == "youth"
    assert result["fee_h2"] == 30.0


def test_r21_student_adult():
    """R-21: A student member who is also adult (>= 18, < 65).

    Per R-20: student takes precedence over adult.
    """
    member = {
        "member_id": "M0013",
        "first_name": "Marco",
        "last_name": "Rossi",
        "birth_date": "1995-06-15",
        "status": "student",
        "joined": "2026-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "student"
    assert result["fee_h1"] == 40.0  # student fee 80 / 2
    assert result["class_h2"] == "student"
    assert result["fee_h2"] == 40.0


def test_r21_left_exactly_on_h1_end():
    """R-21: A member who leaves on 2026-06-30 (last day of H1).

    Member is a member on 06-30, so owes H1.
    Not a member on 07-01, so does not owe H2.
    """
    member = {
        "member_id": "M0014",
        "first_name": "Nina",
        "last_name": "Fischer",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "2026-06-30",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["class_h2"] == ""
    assert result["fee_h2"] == 0.0


def test_r21_joined_exactly_on_h2_start():
    """R-21: A member who joins on 2026-07-01 (first day of H2).

    Member is a member on 07-01, so owes H2.
    Not a member in H1, so does not owe H1.
    """
    member = {
        "member_id": "M0015",
        "first_name": "Oscar",
        "last_name": "Weber",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2026-07-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == ""
    assert result["fee_h1"] == 0.0
    assert result["class_h2"] == "adult"
    assert result["fee_h2"] == 60.0


def test_r21_class_changes_during_h2():
    """R-21: A member whose class changes during H2.

    Member is regular adult from 2026-01-01, turns 65 on 2026-09-01.
    On 2026-01-01: adult. On 2026-07-01: adult.
    On 2026-09-01: pensioner (age >= 65).
    First day of H1 on which member is a member: 2026-01-01 -> adult.
    First day of H2 on which member is a member: 2026-07-01 -> adult (still adult on that day).
    """
    member = {
        "member_id": "M0016",
        "first_name": "Peter",
        "last_name": "Horn",
        "birth_date": "1961-09-01",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    # On 2026-07-01, age = 64 (not yet 65, so adult)
    assert result["class_h1"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["class_h2"] == "adult"
    assert result["fee_h2"] == 60.0


def test_r21_class_changes_during_h1():
    """R-21: A member whose class changes during H1.

    Member is regular adult, turns 65 on 2026-03-15.
    First day of H1 on which member is a member: 2026-01-01 -> adult (age 64).
    First day of H2 on which member is a member: 2026-07-01 -> pensioner (age 65).
    """
    member = {
        "member_id": "M0017",
        "first_name": "Ruth",
        "last_name": "Klein",
        "birth_date": "1961-03-15",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    # On 2026-01-01, age = 64 -> adult
    assert result["class_h1"] == "adult"
    assert result["fee_h1"] == 60.0
    # On 2026-07-01, age = 65 -> pensioner
    assert result["class_h2"] == "pensioner"
    assert result["fee_h2"] == 40.0


def test_r21_member_not_active_in_year():
    """R-21: A member who joined after the year (no membership in 2026).

    Member joined 2027-01-01, so not a member in 2026.
    """
    member = {
        "member_id": "M0018",
        "first_name": "Stefan",
        "last_name": "Gross",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2027-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == ""
    assert result["fee_h1"] == 0.0
    assert result["class_h2"] == ""
    assert result["fee_h2"] == 0.0


def test_r21_member_left_before_year():
    """R-21: A member who left before the year (no membership in 2026).

    Member left 2025-12-31, so not a member in 2026.
    """
    member = {
        "member_id": "M0019",
        "first_name": "Tina",
        "last_name": "Braun",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "2025-12-31",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == ""
    assert result["fee_h1"] == 0.0
    assert result["class_h2"] == ""
    assert result["fee_h2"] == 0.0


def test_r21_youth_becomes_adult_on_h2_start():
    """R-21: A member who turns 18 exactly on 2026-07-01.

    On 2026-01-01: age 17 -> youth. On 2026-07-01: age 18 -> adult.
    """
    member = {
        "member_id": "M0020",
        "first_name": "Ursula",
        "last_name": "Vogt",
        "birth_date": "2008-07-01",
        "status": "regular",
        "joined": "2026-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "youth"
    assert result["fee_h1"] == 30.0
    assert result["class_h2"] == "adult"
    assert result["fee_h2"] == 60.0


def test_r21_pensioner_boundary_on_h1_start():
    """R-21: A member who turns 65 exactly on 2026-01-01.

    On 2026-01-01: age 65 -> pensioner (status regular but age >= 65).
    """
    member = {
        "member_id": "M0021",
        "first_name": "Victor",
        "last_name": "Winkler",
        "birth_date": "1961-01-01",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    # On 2026-01-01, age = 65 -> pensioner (age >= 65)
    assert result["class_h1"] == "pensioner"
    assert result["fee_h1"] == 40.0
    # On 2026-07-01, age = 65 -> pensioner
    assert result["class_h2"] == "pensioner"
    assert result["fee_h2"] == 40.0


def test_r21_return_type():
    """R-21: Verify return type of compute_half_fees is a dict."""
    member = {
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert isinstance(result, dict)
    assert set(result.keys()) == {"class_h1", "class_h2", "fee_h1", "fee_h2"}


def test_r21_all_keys_present():
    """R-21: All required keys are present in the result."""
    member = {
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert "class_h1" in result
    assert "class_h2" in result
    assert "fee_h1" in result
    assert "fee_h2" in result


def test_r21_h1_empty_string_for_non_owed():
    """R-21: When a half is not owed, class_h should be empty string."""
    member = {
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "status": "student",
        "joined": "2026-07-15",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == ""


def test_r21_fee_for_non_owed_is_zero():
    """R-21: When a half is not owed, the fee should be 0.00."""
    member = {
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "status": "student",
        "joined": "2026-07-15",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["fee_h1"] == 0.0


def test_r21_joined_in_middle_of_h1():
    """R-21: A member who joins on 2026-03-15 (middle of H1).

    Not a member on 2026-01-01, so first day of H1 on which member is a
    member is 2026-03-15. Status is regular, so class_h1 = adult.
    Still active for H2.
    """
    member = {
        "member_id": "M0022",
        "first_name": "Walter",
        "last_name": "Beck",
        "birth_date": "1990-01-01",
        "status": "regular",
        "joined": "2026-03-15",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    assert result["class_h1"] == "adult"
    assert result["fee_h1"] == 60.0
    assert result["class_h2"] == "adult"
    assert result["fee_h2"] == 60.0


def test_r21_student_pensioner_status():
    """R-21: A pensioner status member (age < 65).

    Per R-20: pensioner if status is pensioner OR age >= 65.
    A pensioner status member who is < 65 is still pensioner by status.
    """
    member = {
        "member_id": "M0023",
        "first_name": "Xaver",
        "last_name": "Durr",
        "birth_date": "1995-01-01",
        "status": "pensioner",
        "joined": "2026-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    # Status is pensioner, so class is pensioner regardless of age
    assert result["class_h1"] == "pensioner"
    assert result["fee_h1"] == 40.0
    assert result["class_h2"] == "pensioner"
    assert result["fee_h2"] == 40.0


def test_r21_regular_member_65_or_older():
    """R-21: A regular member who is 65 or older.

    Per R-20: pensioner if status is pensioner OR age >= 65.
    """
    member = {
        "member_id": "M0024",
        "first_name": "Yvonne",
        "last_name": "Engel",
        "birth_date": "1960-06-15",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    # On 2026-01-01, age = 65 -> pensioner
    assert result["class_h1"] == "pensioner"
    assert result["fee_h1"] == 40.0
    # On 2026-07-01, age = 66 -> pensioner
    assert result["class_h2"] == "pensioner"
    assert result["fee_h2"] == 40.0


def test_r21_regular_member_under_18():
    """R-21: A regular member under 18 is youth.

    Per R-20: youth if younger than 18 on that day.
    """
    member = {
        "member_id": "M0025",
        "first_name": "Zoe",
        "last_name": "Hart",
        "birth_date": "2012-06-15",
        "status": "regular",
        "joined": "2026-01-01",
        "left": "",
    }
    result = compute_half_fees(member, 2026, config)
    # On 2026-01-01, age = 13 -> youth
    assert result["class_h1"] == "youth"
    assert result["fee_h1"] == 30.0
    # On 2026-07-01, age = 14 -> youth
    assert result["class_h2"] == "youth"
    assert result["fee_h2"] == 30.0
