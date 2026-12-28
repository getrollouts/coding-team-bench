"""Expected fee outputs for testing."""

# Expected fees for a simple case:
# M0001: adult, regular, member for full year, 10% discount
# M0002: student, regular (changed from student to regular on 2026-03-01)
# M0005: honorary, member for full year, 0 fee
# M0006: regular, left on 2026-04-01, so only H1

EXPECTED_FEES_SIMPLE = [
    {
        "member_id": "M0001",
        "year": 2026,
        "class_h1": "adult",
        "class_h2": "adult",
        "fee_h1": "60.00",
        "fee_h2": "60.00",
        "discount": "12.00",
        "family_reduction": "0.00",
        "fee": "108.00"
    },
    {
        "member_id": "M0002",
        "year": 2026,
        "class_h1": "student",
        "class_h2": "regular",
        "fee_h1": "40.00",
        "fee_h2": "60.00",
        "discount": "10.00",
        "family_reduction": "0.00",
        "fee": "90.00"
    },
    {
        "member_id": "M0003",
        "year": 2026,
        "class_h1": "youth",
        "class_h2": "youth",
        "fee_h1": "30.00",
        "fee_h2": "30.00",
        "discount": "0.00",
        "family_reduction": "0.00",
        "fee": "60.00"
    },
    {
        "member_id": "M0005",
        "year": 2026,
        "class_h1": "honorary",
        "class_h2": "honorary",
        "fee_h1": "0.00",
        "fee_h2": "0.00",
        "discount": "0.00",
        "family_reduction": "0.00",
        "fee": "0.00"
    },
    {
        "member_id": "M0006",
        "year": 2026,
        "class_h1": "adult",
        "class_h2": "",
        "fee_h1": "60.00",
        "fee_h2": "0.00",
        "discount": "0.00",
        "family_reduction": "0.00",
        "fee": "60.00"
    },
]
