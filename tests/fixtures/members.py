"""Fixture data for clubadmin.members module.

Example input and expected output for apply_changes.
Derived from CLIENT_SPEC.md (R-10) and examples/.
"""
import pandas as pd

# Sample members input (subset from examples/members.csv)
members_input = pd.DataFrame([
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
        "first_name": "Bob",
        "last_name": "Meyer",
        "birth_date": "1985-08-20",
        "street": "Bahnhofstrasse 2",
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

# Sample changes input
changes_input = pd.DataFrame([
    {
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "status",
        "new_value": "pensioner",
    },
    {
        "change_id": "C002",
        "date": "2026-03-01",
        "member_id": "M0002",
        "field": "street",
        "new_value": "Neue Strasse 5",
    },
    {
        "change_id": "C003",
        "date": "2026-01-15",
        "member_id": "M9999",
        "field": "status",
        "new_value": "regular",
    },
])

# Expected: C001 and C002 applied, C003 rejected (unknown_member)
# After C001: M0001 status = pensioner
# After C002: M0002 street = Neue Strasse 5
expected_rejected = pd.DataFrame([
    {
        "change_id": "C003",
        "date": "2026-01-15",
        "member_id": "M9999",
        "field": "status",
        "new_value": "regular",
        "reason": "unknown_member",
    },
])
