"""Fixture data for clubadmin.fees module.

Example input and expected output for compute_fees.
Derived from CLIENT_SPEC.md (R-01, R-22, R-23).
"""
import pandas as pd

# Sample members
members_for_fees = pd.DataFrame([
    {
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "status": "regular",
        "family_id": "F001",
        "joined": "2020-01-01",
        "left": "",
    },
    {
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "status": "student",
        "family_id": "F001",
        "joined": "2023-09-01",
        "left": "",
    },
    {
        "member_id": "M0003",
        "first_name": "Carol",
        "last_name": "Weber",
        "birth_date": "1970-03-10",
        "status": "pensioner",
        "family_id": "F002",
        "joined": "2020-01-01",
        "left": "",
    },
])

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
    "family_cap": 260.0,
}

# Sample discounts (empty)
discounts_empty = pd.DataFrame(columns=["member_id", "year", "percent"])

# Expected output columns
expected_columns = ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2", "discount", "family_reduction", "fee"]
