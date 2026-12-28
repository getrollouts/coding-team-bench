"""Contract fixtures for the fees module (src/fees.py).

Derived from CLIENT_SPEC.md and examples/.
"""

# Example config
EXAMPLE_CONFIG = {
    "year": 2026,
    "today": "2026-11-06",
    "fees": {
        "adult": 120,
        "youth": 60,
        "student": 80,
        "pensioner": 80,
        "honorary": 0,
    },
    "family_cap": 260,
    "due_date": "2026-03-31",
    "collection_date": "2027-01-15",
    "creditor": {
        "name": "SC Example",
        "iban": "CH9300762011623852957",
        "creditor_id": "CH12ZZZ00000012345",
    },
    "return_fee": 5,
    "reminder_fees": {
        "1": 0,
        "2": 10,
        "3": 20,
    },
}

# Example member: adult, member all year
EXAMPLE_MEMBER_ADULT_ALLYEAR = {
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
}

# Expected fee for adult member all year: H1=60.00, H2=60.00, total=120.00
EXPECTED_FEE_ADULT_ALLYEAR = {
    "member_id": "M0001",
    "year": 2026,
    "class_h1": "adult",
    "class_h2": "adult",
    "fee_h1": 60.00,
    "fee_h2": 60.00,
    "discount": 0.00,
    "family_reduction": 0.00,
    "fee": 120.00,
}

# Example member: honorary (fee = 0)
EXAMPLE_MEMBER_HONORARY = {
    "member_id": "M0002",
    "first_name": "Bob",
    "last_name": "Jones",
    "birth_date": "1950-01-01",
    "street": "Street 2",
    "zip": "1000",
    "city": "City2",
    "email": "bob@example.ch",
    "iban": "",
    "family_id": "",
    "status": "honorary",
    "joined": "2010-01-01",
    "left": "",
}

# Expected fee for honorary member: 0.00
EXPECTED_FEE_HONORARY = {
    "member_id": "M0002",
    "year": 2026,
    "class_h1": "honorary",
    "class_h2": "honorary",
    "fee_h1": 0.00,
    "fee_h2": 0.00,
    "discount": 0.00,
    "family_reduction": 0.00,
    "fee": 0.00,
}

# Fees headers
FEES_HEADERS = [
    "member_id", "year", "class_h1", "class_h2",
    "fee_h1", "fee_h2", "discount", "family_reduction", "fee",
]
