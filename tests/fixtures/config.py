"""Example config fixture."""

CONFIG = {
    "year": 2026,
    "today": "2026-12-15",
    "fees": {
        "adult": 120,
        "youth": 60,
        "student": 80,
        "pensioner": 80,
        "honorary": 0
    },
    "family_cap": 260,
    "due_date": "2026-03-31",
    "collection_date": "2027-01-15",
    "creditor": {
        "name": "SC Example",
        "iban": "CH9300762011623852957",
        "creditor_id": "CH12ZZZ00000012345"
    },
    "return_fee": 5,
    "reminder_fees": {
        "1": 0,
        "2": 10,
        "3": 20
    }
}
