"""Fixture data for clubadmin.audit module.

Example input and expected output for write_audit.
Derived from CLIENT_SPEC.md (R-13).
"""
import pandas as pd

# Sample applied changes
applied_changes = [
    {
        "date": "2026-02-01",
        "change_id": "C001",
        "member_id": "M0001",
        "field": "status",
        "old_value": "regular",
        "new_value": "pensioner",
    },
    {
        "date": "2026-03-01",
        "change_id": "C002",
        "member_id": "M0002",
        "field": "street",
        "old_value": "Bahnhofstrasse 2",
        "new_value": "Neue Strasse 5",
    },
]

# Sample deleted members
deleted_members = [
    {
        "request_id": "R001",
        "member_id": "M0003",
        "date": "2026-04-01",
    },
]

# Expected audit output
expected_audit = pd.DataFrame([
    {
        "date": "2026-02-01",
        "change_id": "C001",
        "member_id": "M0001",
        "field": "status",
        "old_value": "regular",
        "new_value": "pensioner",
    },
    {
        "date": "2026-03-01",
        "change_id": "C002",
        "member_id": "M0002",
        "field": "street",
        "old_value": "Bahnhofstrasse 2",
        "new_value": "Neue Strasse 5",
    },
    {
        "date": "2026-04-01",
        "change_id": "",
        "member_id": "M0003",
        "field": "",
        "old_value": "",
        "new_value": "",
    },
])
