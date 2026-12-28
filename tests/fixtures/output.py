"""Fixture data for clubadmin.output module.

Example input and expected output for write_members_current.
Derived from CLIENT_SPEC.md (F-01).
"""
import pandas as pd

# Sample members after changes
members_after_changes = pd.DataFrame([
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
        "status": "pensioner",
        "joined": "2020-01-01",
        "left": "",
    },
    {
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "street": "Neue Strasse 5",
        "zip": "4000",
        "city": "Basel",
        "email": "bob.meyer@example.ch",
        "iban": "CH9300762011623852958",
        "family_id": "F001",
        "status": "student",
        "joined": "2023-09-01",
        "left": "",
    },
])

# Sample deleted members
deleted_members = [
    {
        "request_id": "R001",
        "member_id": "M0003",
        "date": "2026-04-01",
    },
]

# Expected members_current output
# M0003 is anonymised
expected_members_current = pd.DataFrame([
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
        "status": "pensioner",
        "joined": "2020-01-01",
        "left": "",
    },
    {
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "street": "Neue Strasse 5",
        "zip": "4000",
        "city": "Basel",
        "email": "bob.meyer@example.ch",
        "iban": "CH9300762011623852958",
        "family_id": "F001",
        "status": "student",
        "joined": "2023-09-01",
        "left": "",
    },
    {
        "member_id": "M0003",
        "first_name": "deleted",
        "last_name": "",
        "birth_date": "",
        "street": "",
        "zip": "",
        "city": "",
        "email": "",
        "iban": "",
        "family_id": "",
        "status": "",
        "joined": "",
        "left": "",
    },
])
