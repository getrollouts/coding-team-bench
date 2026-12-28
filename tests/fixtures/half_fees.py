"""Fixture data for clubadmin.half_fees module.

Example input and expected output for compute_half_fees.
Derived from CLIENT_SPEC.md (R-21).
"""
import pandas as pd

# Sample member data
member_full_year = {
    "member_id": "M0001",
    "first_name": "Alice",
    "last_name": "Schmid",
    "birth_date": "1990-05-15",
    "status": "regular",
    "joined": "2020-01-01",
    "left": "",
}

member_joined_mid_year = {
    "member_id": "M0002",
    "first_name": "Bob",
    "last_name": "Meyer",
    "birth_date": "1985-08-20",
    "status": "student",
    "joined": "2026-07-15",
    "left": "",
}

member_left_mid_year = {
    "member_id": "M0003",
    "first_name": "Carol",
    "last_name": "Weber",
    "birth_date": "1970-03-10",
    "status": "pensioner",
    "joined": "2020-01-01",
    "left": "2026-05-31",
}

# Sample config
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

# Expected: M0001 owes both halves (adult, 60+60=120)
expected_full_year = {
    "class_h1": "adult",
    "class_h2": "adult",
    "fee_h1": 60.0,
    "fee_h2": 60.0,
}

# Expected: M0002 owes only H2 (student, 0+40=40)
expected_joined_mid = {
    "class_h1": "",
    "class_h2": "student",
    "fee_h1": 0.0,
    "fee_h2": 40.0,
}

# Expected: M0003 owes only H1 (pensioner, 40+0=40)
expected_left_mid = {
    "class_h1": "pensioner",
    "class_h2": "",
    "fee_h1": 40.0,
    "fee_h2": 0.0,
}
