"""Fixture data for clubadmin.fee_class module.

Example input and expected output for compute_fee_class.
Derived from CLIENT_SPEC.md (R-20).
"""

# Sample member data
member_regular = {
    "member_id": "M0001",
    "first_name": "Alice",
    "last_name": "Schmid",
    "birth_date": "1990-05-15",
    "status": "regular",
}

member_honorary = {
    "member_id": "M0002",
    "first_name": "Bob",
    "last_name": "Meyer",
    "birth_date": "1950-01-01",
    "status": "honorary",
}

member_student = {
    "member_id": "M0003",
    "first_name": "Carol",
    "last_name": "Weber",
    "birth_date": "2005-06-01",
    "status": "student",
}

member_pensioner = {
    "member_id": "M0004",
    "first_name": "David",
    "last_name": "Fischer",
    "birth_date": "1960-03-10",
    "status": "pensioner",
}

# Expected results for 2026-06-15
# Alice: born 1990, age 36, regular -> adult
expected_regular = "adult"
# Bob: honorary -> honorary regardless of age
expected_honorary = "honorary"
# Carol: born 2005, age 21, student -> student
expected_student = "student"
# David: born 1960, age 66, pensioner -> pensioner
expected_pensioner = "pensioner"

# Edge case: youth boundary
# Someone born 2008-11-07, on 2026-11-07 age=18 -> adult
# Someone born 2008-11-08, on 2026-11-07 age=17 -> youth
member_youth_edge = {
    "member_id": "M0005",
    "first_name": "Eve",
    "last_name": "Huber",
    "birth_date": "2008-11-08",
    "status": "regular",
}
# On 2026-11-07: age 17 -> youth
expected_youth = "youth"
# On 2026-11-08: age 18 -> adult
expected_youth_next_day = "adult"
