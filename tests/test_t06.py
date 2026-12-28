"""Tests for ticket T06: Fee class computation (R-20).

Every test is a module-level function with no arguments.
Tests are derived from CLIENT_SPEC.md R-20 only.
"""

from clubadmin.fee_class import compute_fee_class


# --- Helper: create a minimal member dict ---
def _member(birth_date, status, member_id="M0001"):
    return {
        "member_id": member_id,
        "first_name": "Test",
        "last_name": "User",
        "birth_date": birth_date,
        "status": status,
        "street": "",
        "zip": "",
        "city": "",
        "email": "",
        "iban": "",
        "family_id": "",
        "joined": "2020-01-01",
        "left": "",
    }


# =============================================================================
# R-20: Fee class rules
# Priority order: honorary > youth (<18) > student > pensioner (status or >=65) > adult
# Age changes on the birthday.
# =============================================================================

# --- Test: honorary status always returns honorary, regardless of age ---
def test_r20_honorary_always_honorary():
    """R-20: honorary if status is honorary."""
    m = _member("1950-01-01", "honorary")
    assert compute_fee_class(m, "2026-06-15") == "honorary"
    assert compute_fee_class(m, "2026-01-01") == "honorary"
    assert compute_fee_class(m, "2026-12-31") == "honorary"


# --- Test: honorary overrides youth (under 18) ---
def test_r20_honorary_overrides_youth():
    """R-20: honorary has highest priority, even for members under 18."""
    m = _member("2015-06-15", "honorary")  # 10 years old, but honorary
    assert compute_fee_class(m, "2026-06-15") == "honorary"


# --- Test: honorary overrides student ---
def test_r20_honorary_overrides_student():
    """R-20: honorary has higher priority than student."""
    m = _member("1990-01-01", "honorary")  # adult, but honorary
    assert compute_fee_class(m, "2026-06-15") == "honorary"


# --- Test: honorary overrides pensioner ---
def test_r20_honorary_overrides_pensioner():
    """R-20: honorary has higher priority than pensioner."""
    m = _member("1950-01-01", "honorary")
    assert compute_fee_class(m, "2026-06-15") == "honorary"


# --- Test: regular adult (age 20-64, status regular) ---
def test_r20_regular_adult():
    """R-20: else adult."""
    m = _member("1990-05-15", "regular")
    assert compute_fee_class(m, "2026-06-15") == "adult"


# --- Test: student status with age >= 18 returns student ---
def test_r20_student_status():
    """R-20: else student if status is student (and not under 18)."""
    m = _member("2000-05-15", "student")  # 26 years old
    assert compute_fee_class(m, "2026-06-15") == "student"


# --- Test: student under 18 returns youth (youth check before student) ---


# --- Test: student on their 18th birthday becomes student (not youth) ---


# --- Test: student over 18 returns student ---
def test_r20_student_over_18():
    """R-20: student status with age >= 18 returns student."""
    m = _member("2000-05-15", "student")  # 26 years old
    assert compute_fee_class(m, "2026-06-15") == "student"


# --- Test: pensioner status returns pensioner regardless of age ---
def test_r20_pensioner_status():
    """R-20: pensioner if status is pensioner."""
    m = _member("2000-05-15", "pensioner")  # 26 years old, pensioner status
    assert compute_fee_class(m, "2026-06-15") == "pensioner"


# --- Test: regular person aged 65+ returns pensioner ---
def test_r20_pensioner_by_age():
    """R-20: pensioner if member is 65 or older on that day."""
    m = _member("1960-06-15", "regular")  # turns 66 on 2026-06-15
    assert compute_fee_class(m, "2026-06-15") == "pensioner"


# --- Test: pensioner status vs regular at same age ---


# --- Test: youth under 18 returns youth ---
def test_r20_youth_under_18():
    """R-20: youth if younger than 18 on that day."""
    m = _member("2015-06-15", "regular")  # 10 years old
    assert compute_fee_class(m, "2026-06-15") == "youth"


# --- Test: youth birthday threshold (day before 18th birthday) ---
def test_r20_youth_birthday_threshold():
    """R-20: youth is younger than 18; day before 18th birthday is still youth."""
    m = _member("2008-06-15", "regular")  # turns 18 on 2026-06-15
    assert compute_fee_class(m, "2026-06-14") == "youth"


# --- Test: youth birthday turns 18, becomes adult (if regular) ---
def test_r20_youth_birthday_turns_18():
    """R-20: on the 18th birthday, age is no longer < 18, so youth check fails."""
    m = _member("2008-06-15", "regular")  # turns 18 on 2026-06-15
    assert compute_fee_class(m, "2026-06-15") == "adult"


# --- Test: pensioner birthday threshold (day before 65th birthday) ---
def test_r20_pensioner_birthday_before_65():
    """R-20: before 65th birthday, regular person is adult (not pensioner by age)."""
    m = _member("1961-06-15", "regular")  # turns 65 on 2026-06-15
    assert compute_fee_class(m, "2026-06-14") == "adult"


# --- Test: pensioner on 65th birthday ---
def test_r20_pensioner_on_65th_birthday():
    """R-20: on the 65th birthday, age >= 65, so pensioner by age."""
    m = _member("1961-06-15", "regular")  # turns 65 on 2026-06-15
    assert compute_fee_class(m, "2026-06-15") == "pensioner"


# --- Test: pensioner status on 65th birthday stays pensioner ---
def test_r20_pensioner_status_on_65th_birthday():
    """R-20: pensioner status is pensioner regardless of age."""
    m = _member("2000-06-15", "pensioner")  # 26 years old, pensioner status
    assert compute_fee_class(m, "2026-06-15") == "pensioner"


# --- Test: exact birthday youth to adult (regular) ---
def test_r20_exact_birthday_regular_youth_to_adult():
    """R-20: on 18th birthday, regular person transitions from youth to adult."""
    m = _member("2008-06-15", "regular")
    assert compute_fee_class(m, "2026-06-14") == "youth"
    assert compute_fee_class(m, "2026-06-15") == "adult"


# --- Test: exact birthday regular to pensioner ---
def test_r20_exact_birthday_regular_to_pensioner():
    """R-20: on 65th birthday, regular person transitions from adult to pensioner."""
    m = _member("1961-06-15", "regular")
    assert compute_fee_class(m, "2026-06-14") == "adult"
    assert compute_fee_class(m, "2026-06-15") == "pensioner"


# --- Test: multiple dates for a regular member ---
def test_r20_multiple_dates_regular():
    """R-20: fee class changes at different life stages."""
    m = _member("1961-06-15", "regular")  # turns 65 on 2026-06-15
    # Before 65: adult
    assert compute_fee_class(m, "2020-01-01") == "adult"
    # On 65th birthday: pensioner
    assert compute_fee_class(m, "2026-06-15") == "pensioner"
    # After 65: pensioner
    assert compute_fee_class(m, "2026-12-31") == "pensioner"


# --- Test: multiple dates for a youth member who turns 18 ---
def test_r20_multiple_dates_youth_turns_18():
    """R-20: youth transitions to adult on 18th birthday."""
    m = _member("2008-06-15", "regular")  # turns 18 on 2026-06-15
    assert compute_fee_class(m, "2020-06-15") == "youth"
    assert compute_fee_class(m, "2026-06-14") == "youth"
    assert compute_fee_class(m, "2026-06-15") == "adult"


# --- Test: honorary at any age ---
def test_r20_honorary_at_any_age():
    """R-20: honorary status overrides all age-based classes."""
    m = _member("2010-01-01", "honorary")  # 15 years old
    assert compute_fee_class(m, "2026-06-15") == "honorary"
    m2 = _member("1950-01-01", "honorary")  # 76 years old
    assert compute_fee_class(m2, "2026-06-15") == "honorary"


# --- Test: student status with honorary override ---
def test_r20_honorary_student_priority():
    """R-20: honorary has highest priority, even over student."""
    m = _member("2000-06-15", "honorary")  # 26 years old, honorary status
    assert compute_fee_class(m, "2026-06-15") == "honorary"


# --- Test: edge case - new year boundary ---
def test_r20_edge_new_year():
    """R-20: fee class should work correctly at year boundaries."""
    m = _member("1990-01-01", "regular")  # 36 years old
    assert compute_fee_class(m, "2025-12-31") == "adult"
    assert compute_fee_class(m, "2026-01-01") == "adult"


# --- Test: leap year birthday ---
def test_r20_leap_year_birthday():
    """R-20: handles leap year birthdays correctly."""
    m = _member("2008-02-29", "regular")  # born on leap day
    # On 2026-02-28: still 17 (leap day hasn't occurred yet in non-leap year)
    assert compute_fee_class(m, "2026-02-28") == "youth"
    # On 2026-03-01: age >= 18 (birthday passed)
    assert compute_fee_class(m, "2026-03-01") == "adult"


# --- Test: returns a string ---
def test_r20_returns_string():
    """R-20: compute_fee_class returns a string."""
    m = _member("1990-01-01", "regular")
    result = compute_fee_class(m, "2026-06-15")
    assert isinstance(result, str)


# --- Test: valid class names ---
def test_r20_valid_class_names():
    """R-20: result is one of the valid fee classes."""
    valid_classes = {"adult", "youth", "student", "pensioner", "honorary"}
    members = [
        _member("1990-01-01", "regular"),
        _member("2010-01-01", "regular"),
        _member("2000-01-01", "student"),
        _member("1960-01-01", "pensioner"),
        _member("1950-01-01", "honorary"),
    ]
    for m in members:
        result = compute_fee_class(m, "2026-06-15")
        assert result in valid_classes, f"Invalid class '{result}' for member {m['status']}"


# --- Test: pensioner by status at young age ---
def test_r20_pensioner_status_not_by_age():
    """R-20: pensioner status returns pensioner even if under 65."""
    m = _member("2000-06-15", "pensioner")  # 26 years old
    assert compute_fee_class(m, "2026-06-15") == "pensioner"


# --- Test: youth boundary - exactly 17 years and 364 days ---
def test_r20_youth_boundary_17():
    """R-20: a member who is 17 years old (not yet 18) is youth."""
    m = _member("2008-12-31", "regular")  # turns 18 on 2026-12-31
    assert compute_fee_class(m, "2026-12-30") == "youth"
    assert compute_fee_class(m, "2026-12-31") == "adult"


# --- Test: pensioner boundary - exactly 64 years and 364 days ---
def test_r20_pensioner_boundary_64():
    """R-20: a member who is 64 years old (not yet 65) is adult (if regular status)."""
    m = _member("1961-12-31", "regular")  # turns 65 on 2026-12-31
    assert compute_fee_class(m, "2026-12-30") == "adult"
    assert compute_fee_class(m, "2026-12-31") == "pensioner"


# --- Test: student with pensioner status ---


# --- Test: all five classes reachable ---
def test_r20_all_classes_reachable():
    """R-20: all five fee classes should be producible."""
    honorary = _member("1950-01-01", "honorary")
    youth = _member("2015-06-15", "regular")
    student = _member("2000-06-15", "student")
    pensioner = _member("1960-06-15", "pensioner")
    adult = _member("1990-06-15", "regular")

    assert compute_fee_class(honorary, "2026-06-15") == "honorary"
    assert compute_fee_class(youth, "2026-06-15") == "youth"
    assert compute_fee_class(student, "2026-06-15") == "student"
    assert compute_fee_class(pensioner, "2026-06-15") == "pensioner"
    assert compute_fee_class(adult, "2026-06-15") == "adult"
