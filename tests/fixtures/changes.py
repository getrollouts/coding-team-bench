"""Example changes fixture."""

CHANGES = [
    {
        "change_id": "1",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "street",
        "new_value": "Neue Strasse 10"
    },
    {
        "change_id": "2",
        "date": "2026-03-01",
        "member_id": "M0002",
        "field": "status",
        "new_value": "regular"
    },
    {
        "change_id": "3",
        "date": "2026-04-01",
        "member_id": "M0006",
        "field": "left",
        "new_value": "2026-04-01"
    },
    {
        "change_id": "4",
        "date": "2026-05-01",
        "member_id": "M9999",
        "field": "street",
        "new_value": "Unknown"
    },
    {
        "change_id": "5",
        "date": "2026-06-01",
        "member_id": "M0001",
        "field": "invalid_field",
        "new_value": "test"
    },
]

# Expected rejected changes
EXPECTED_REJECTED = [
    {
        "change_id": "4",
        "member_id": "M9999",
        "field": "street",
        "reason": "unknown_member"
    },
    {
        "change_id": "5",
        "member_id": "M0001",
        "field": "invalid_field",
        "reason": "unknown_field"
    },
]
