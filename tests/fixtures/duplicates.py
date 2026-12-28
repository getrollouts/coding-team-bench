"""Fixture data for clubadmin.duplicates module.

Example input and expected output for find_duplicates.
Derived from CLIENT_SPEC.md (R-11, R-12).
"""
import pandas as pd

# Sample members with potential duplicates
members_for_duplicates = pd.DataFrame([
    {
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice.schmid@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    },
    {
        "member_id": "M0002",
        "first_name": "Alice",
        "last_name": "Schmidt",
        "birth_date": "1990-05-15",
        "street": "Andere Strasse 2",
        "zip": "4001",
        "city": "Basel",
        "email": "alice.schmidt@example.ch",
        "iban": "CH9300762011623852958",
        "family_id": "F002",
        "status": "regular",
        "joined": "2021-01-01",
        "left": "",
    },
    {
        "member_id": "M0003",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "street": "Strasse 3",
        "zip": "4002",
        "city": "Basel",
        "email": "bob.meyer@example.ch",
        "iban": "CH9300762011623852959",
        "family_id": "F003",
        "status": "student",
        "joined": "2023-09-01",
        "left": "",
    },
    {
        "member_id": "M0004",
        "first_name": "Bob",
        "last_name": "Meier",
        "birth_date": "1985-08-20",
        "street": "Strasse 4",
        "zip": "4003",
        "city": "Basel",
        "email": "bob.meier@example.ch",
        "iban": "CH9300762011623852960",
        "family_id": "F004",
        "status": "regular",
        "joined": "2022-01-01",
        "left": "",
    },
])

# Expected: M0001-M0002 (name_birth, Levenshtein <= 2), M0003-M0004 (name_birth)
# No email duplicates since all emails differ
expected_duplicates = pd.DataFrame([
    {
        "member_id_a": "M0001",
        "member_id_b": "M0002",
        "reason": "name_birth",
    },
    {
        "member_id_a": "M0003",
        "member_id_b": "M0004",
        "reason": "name_birth",
    },
])
