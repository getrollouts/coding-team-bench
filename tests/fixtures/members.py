"""Contract fixtures for the members module (src/members.py).

Derived from CLIENT_SPEC.md and examples/.
"""

# Example members (subset of examples/members.csv)
EXAMPLE_MEMBERS = [
    {
        "member_id": "M0030",
        "first_name": "Elena",
        "last_name": "Brunner",
        "birth_date": "1961-03-05",
        "street": "Schulweg 115",
        "zip": "4310",
        "city": "Rheinfelden",
        "email": "elena.brunner40@example.ch",
        "iban": "CH5277204056086569070",
        "family_id": "F001",
        "status": "regular",
        "joined": "1990-10-22",
        "left": "",
    },
    {
        "member_id": "M0888",
        "first_name": "Hans",
        "last_name": "Mueller",
        "birth_date": "1974-08-23",
        "street": "Dorfstrasse 93",
        "zip": "4058",
        "city": "Basel",
        "email": "hans.huber69@example.ch",
        "iban": "",
        "family_id": "F002",
        "status": "regular",
        "joined": "2008-08-13",
        "left": "",
    },
    {
        "member_id": "M0999",
        "first_name": "Katrin",
        "last_name": "Gerber",
        "birth_date": "1984-07-23",
        "street": "Bahnhofstrasse 26",
        "zip": "4058",
        "city": "Basel",
        "email": "katrin.gerber23@example.ch",
        "iban": "",
        "family_id": "",
        "status": "regular",
        "joined": "2019-06-10",
        "left": "2025-12-15",
    },
]

# Example changes (from examples/member_changes.csv)
EXAMPLE_CHANGES = [
    {
        "change_id": "1",
        "date": "2026-07-04",
        "member_id": "M6688",
        "field": "left",
        "new_value": "2026-07-04",
    },
    {
        "change_id": "3",
        "date": "2026-02-16",
        "member_id": "M5875",
        "field": "street",
        "new_value": "Bahnhofstrasse 73",
    },
    {
        "change_id": "99",
        "date": "2026-01-01",
        "member_id": "M9999",
        "field": "status",
        "new_value": "regular",
    },
    {
        "change_id": "100",
        "date": "2026-01-01",
        "member_id": "M0030",
        "field": "member_id",
        "new_value": "M0031",
    },
]

# Expected rejected changes for the example
EXPECTED_REJECTED = [
    {
        "change_id": "99",
        "member_id": "M9999",
        "field": "status",
        "reason": "unknown_member",
    },
    {
        "change_id": "100",
        "member_id": "M0030",
        "field": "member_id",
        "reason": "unknown_field",
    },
]

# Expected members_current headers
MEMBERS_CURRENT_HEADERS = [
    "member_id", "first_name", "last_name", "birth_date", "street", "zip",
    "city", "email", "iban", "family_id", "status", "joined", "left",
]

# Expected rejected_changes headers
REJECTED_CHANGES_HEADERS = ["change_id", "member_id", "field", "reason"]

# Expected audit headers
AUDIT_HEADERS = ["date", "change_id", "member_id", "field", "old_value", "new_value"]
