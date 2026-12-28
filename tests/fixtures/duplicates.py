"""Contract fixtures for the duplicates module (src/duplicates.py).

Derived from CLIENT_SPEC.md and examples/.
"""

# Example members with known duplicates
# Two members with same email
EXAMPLE_MEMBERS_EMAIL_DUP = [
    {
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Smith",
        "birth_date": "1980-01-01",
        "street": "Street 1",
        "zip": "1000",
        "city": "City1",
        "email": "alice@example.ch",
        "iban": "",
        "family_id": "",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    },
    {
        "member_id": "M0002",
        "first_name": "Bob",
        "last_name": "Jones",
        "birth_date": "1980-01-01",
        "street": "Street 2",
        "zip": "1000",
        "city": "City2",
        "email": "ALICE@EXAMPLE.CH",
        "iban": "",
        "family_id": "",
        "status": "regular",
        "joined": "2021-01-01",
        "left": "",
    },
]

# Expected duplicate pairs
# For email duplicates: member_id_a < member_id_b, reason = 'email'
EXPECTED_DUPLICATES_EMAIL = [
    {
        "member_id_a": "M0001",
        "member_id_b": "M0002",
        "reason": "email",
    },
]

# Duplicates headers
DUPLICATES_HEADERS = ["member_id_a", "member_id_b", "reason"]
