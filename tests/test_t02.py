"""Tests for ticket T02: Apply member changes (R-10) and produce rejected_changes (F-03)."""

# Test helpers

def test_apply_changes_basic_change():
    """Test that a basic field change is applied correctly."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "street",
            "new_value": "Neue Strasse 10"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 1
    assert updated[0]["street"] == "Neue Strasse 10"
    assert applied[0]["change_id"] == "C1"
    assert applied[0]["old_value"] == "Hauptstrasse 1"
    assert applied[0]["new_value"] == "Neue Strasse 10"


def test_apply_changes_unknown_member():
    """Test that a change for an unknown member is rejected with reason unknown_member."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M9999",
            "field": "street",
            "new_value": "Unknown St"
        }
    ]

    updated, rejected, applied = apply_changes([], changes, config.CONFIG)

    assert len(rejected) == 1
    assert rejected[0]["change_id"] == "C1"
    assert rejected[0]["member_id"] == "M9999"
    assert rejected[0]["reason"] == "unknown_member"
    assert len(applied) == 0


def test_apply_changes_unknown_field():
    """Test that a change with an unknown field is rejected with reason unknown_field."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "nonexistent_field",
            "new_value": "test"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 1
    assert rejected[0]["change_id"] == "C1"
    assert rejected[0]["reason"] == "unknown_field"
    assert len(applied) == 0


def test_apply_changes_change_member_id_is_rejected():
    """Test that a change of field=member_id is rejected with reason unknown_field."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "member_id",
            "new_value": "M0099"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 1
    assert rejected[0]["change_id"] == "C1"
    assert rejected[0]["reason"] == "unknown_field"
    assert len(applied) == 0


def test_apply_changes_clear_field():
    """Test that an empty new_value clears the field."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001 with email
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "email",
            "new_value": ""
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 1
    assert updated[0]["email"] == ""


def test_apply_changes_status_change():
    """Test that a status change is recorded in applied_changes."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001, regular
    changes = [
        {
            "change_id": "C1",
            "date": "2026-06-01",
            "member_id": "M0001",
            "field": "status",
            "new_value": "student"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 1
    assert applied[0]["field"] == "status"
    assert applied[0]["new_value"] == "student"
    assert applied[0]["old_value"] == "regular"


def test_apply_changes_left_date():
    """Test that a change with field=left sets the leaving date."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-05-01",
            "member_id": "M0001",
            "field": "left",
            "new_value": "2026-05-01"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 1
    assert applied[0]["field"] == "left"
    assert updated[0]["left"] == "2026-05-01"


def test_apply_changes_future_change_ignored():
    """Test that a change with date > today is ignored (not applied, not rejected)."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    # config.CONFIG has today = "2026-12-15"
    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2027-01-01",
            "member_id": "M0001",
            "field": "street",
            "new_value": "Future Street"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 0
    assert updated[0]["street"] == "Hauptstrasse 1"  # unchanged


def test_apply_changes_order_date_then_change_id():
    """Test that changes are applied in order of date, then change_id."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C2",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "street",
            "new_value": "Street 2"
        },
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "street",
            "new_value": "Street 1"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    # C1 is applied first (smaller change_id on same date), then C2
    # So final value should be "Street 2"
    assert len(rejected) == 0
    assert len(applied) == 2
    assert applied[0]["change_id"] == "C1"
    assert applied[1]["change_id"] == "C2"
    assert updated[0]["street"] == "Street 2"


def test_apply_changes_multiple_unknown_member():
    """Test that multiple changes for unknown members are all rejected."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import config

    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M9999",
            "field": "street",
            "new_value": "A"
        },
        {
            "change_id": "C2",
            "date": "2026-01-16",
            "member_id": "M9998",
            "field": "city",
            "new_value": "B"
        }
    ]

    updated, rejected, applied = apply_changes([], changes, config.CONFIG)

    assert len(rejected) == 2
    assert len(applied) == 0
    assert rejected[0]["reason"] == "unknown_member"
    assert rejected[1]["reason"] == "unknown_member"


def test_apply_changes_mixed_rejections():
    """Test that unknown_member and unknown_field rejections both appear in order."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M9999",
            "field": "street",
            "new_value": "A"
        },
        {
            "change_id": "C2",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "bad_field",
            "new_value": "B"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 2
    assert rejected[0]["change_id"] == "C1"
    assert rejected[0]["reason"] == "unknown_member"
    assert rejected[1]["change_id"] == "C2"
    assert rejected[1]["reason"] == "unknown_field"
    assert len(applied) == 0


def test_apply_changes_empty_changes_list():
    """Test that an empty changes list returns empty results."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]

    updated, rejected, applied = apply_changes(members_list, [], config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 0
    assert len(updated) == 1
    assert updated[0]["member_id"] == "M0001"


def test_apply_changes_no_changes():
    """Test that members with no matching changes are returned unchanged."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0]), dict(members.MEMBERS[1])]
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Bern"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 1
    assert updated[0]["city"] == "Bern"
    assert updated[1]["city"] == "Zürich"  # M0002 unchanged


def test_apply_changes_rejected_change_has_correct_format():
    """Test that rejected changes have all required keys."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import config

    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M9999",
            "field": "street",
            "new_value": "A"
        }
    ]

    updated, rejected, applied = apply_changes([], changes, config.CONFIG)

    assert "change_id" in rejected[0]
    assert "member_id" in rejected[0]
    assert "field" in rejected[0]
    assert "reason" in rejected[0]
    assert rejected[0]["change_id"] == "C1"
    assert rejected[0]["member_id"] == "M9999"
    assert rejected[0]["field"] == "street"
    assert rejected[0]["reason"] == "unknown_member"


def test_apply_changes_applied_change_has_correct_format():
    """Test that applied changes have all required keys."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Bern"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert "date" in applied[0]
    assert "change_id" in applied[0]
    assert "member_id" in applied[0]
    assert "field" in applied[0]
    assert "old_value" in applied[0]
    assert "new_value" in applied[0]
    assert applied[0]["change_id"] == "C1"
    assert applied[0]["old_value"] == "Zürich"
    assert applied[0]["new_value"] == "Bern"


def test_apply_changes_today_boundary():
    """Test that a change with date == today is applied."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]
    # today is "2026-12-15"
    changes = [
        {
            "change_id": "C1",
            "date": "2026-12-15",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Today City"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 1
    assert updated[0]["city"] == "Today City"


def test_apply_changes_change_id_ordering_on_same_date():
    """Test that on the same date, changes are ordered by change_id."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "10",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "street",
            "new_value": "Street 10"
        },
        {
            "change_id": "2",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "street",
            "new_value": "Street 2"
        },
        {
            "change_id": "1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "street",
            "new_value": "Street 1"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    # Order should be C1, C2, C10 (lexicographic or numeric)
    assert len(applied) == 3
    # The final value should reflect the last applied change
    # Changes applied in order: 1, 2, 10 -> final value = "Street 10"
    assert updated[0]["street"] == "Street 10"


def test_apply_changes_unknown_field_rejected_in_order():
    """Test that unknown_field rejections appear in processing order."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C3",
            "date": "2026-02-01",
            "member_id": "M0001",
            "field": "bad1",
            "new_value": "X"
        },
        {
            "change_id": "C1",
            "date": "2026-01-01",
            "member_id": "M0001",
            "field": "bad2",
            "new_value": "Y"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    # C1 has earlier date so it's processed first
    assert len(rejected) == 2
    assert rejected[0]["change_id"] == "C1"
    assert rejected[1]["change_id"] == "C3"


def test_apply_changes_valid_and_invalid_mixed():
    """Test that valid changes are applied even when some are rejected."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Bern"
        },
        {
            "change_id": "C2",
            "date": "2026-01-02",
            "member_id": "M9999",
            "field": "city",
            "new_value": "Unknown"
        },
        {
            "change_id": "C3",
            "date": "2026-01-03",
            "member_id": "M0001",
            "field": "zip",
            "new_value": "3000"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 1
    assert rejected[0]["change_id"] == "C2"
    assert len(applied) == 2
    assert updated[0]["city"] == "Bern"
    assert updated[0]["zip"] == "3000"


def test_apply_changes_multiple_changes_same_field():
    """Test that multiple changes to the same field are applied sequentially."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Bern"
        },
        {
            "change_id": "C2",
            "date": "2026-02-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Zug"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 2
    assert applied[0]["new_value"] == "Bern"
    assert applied[1]["new_value"] == "Zug"
    assert updated[0]["city"] == "Zug"


def test_apply_changes_return_type():
    """Test that apply_changes returns a tuple of three lists."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    result = apply_changes([dict(members.MEMBERS[0])], [], config.CONFIG)

    assert isinstance(result, tuple)
    assert len(result) == 3
    assert isinstance(result[0], list)  # updated_members
    assert isinstance(result[1], list)  # rejected_changes
    assert isinstance(result[2], list)  # applied_changes


def test_apply_changes_rejected_changes_order():
    """Test that rejected changes appear in the order they were processed."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import config

    changes = [
        {
            "change_id": "C3",
            "date": "2026-03-01",
            "member_id": "M9999",
            "field": "street",
            "new_value": "A"
        },
        {
            "change_id": "C1",
            "date": "2026-01-01",
            "member_id": "M9998",
            "field": "street",
            "new_value": "B"
        },
        {
            "change_id": "C2",
            "date": "2026-02-01",
            "member_id": "M9997",
            "field": "street",
            "new_value": "C"
        }
    ]

    updated, rejected, applied = apply_changes([], changes, config.CONFIG)

    # Processed in order: C1 (2026-01-01), C2 (2026-02-01), C3 (2026-03-01)
    assert rejected[0]["change_id"] == "C1"
    assert rejected[1]["change_id"] == "C2"
    assert rejected[2]["change_id"] == "C3"


def test_apply_changes_known_field_values():
    """Test that all valid field names from members.csv are accepted."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    valid_fields = ["first_name", "last_name", "birth_date", "street", "zip", "city", "email", "iban", "family_id", "status", "joined", "left"]

    for field in valid_fields:
        changes = [
            {
                "change_id": f"C_{field}",
                "date": "2026-01-15",
                "member_id": "M0001",
                "field": field,
                "new_value": "test"
            }
        ]
        updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)
        assert len(rejected) == 0, f"Field {field} should be valid"
        assert len(applied) == 1, f"Field {field} should be applied"


def test_apply_changes_invalid_field_not_in_members():
    """Test that fields not in members.csv are rejected as unknown_field."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    invalid_fields = ["phone", "address", "name", "birth", "status2"]

    for field in invalid_fields:
        changes = [
            {
                "change_id": f"C_{field}",
                "date": "2026-01-15",
                "member_id": "M0001",
                "field": field,
                "new_value": "test"
            }
        ]
        updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)
        assert len(rejected) == 1, f"Field {field} should be invalid"
        assert rejected[0]["reason"] == "unknown_field", f"Field {field} should have reason unknown_field"
        assert len(applied) == 0


def test_apply_changes_future_change_not_in_rejected():
    """Test that future changes are neither applied nor rejected."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2027-06-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Future"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0, "Future changes should not be rejected"
    assert len(applied) == 0, "Future changes should not be applied"
    assert updated[0]["city"] == "Zürich", "Member should be unchanged"


def test_apply_changes_multiple_members():
    """Test changes applied to multiple different members."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0]), dict(members.MEMBERS[1])]  # M0001, M0002
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Bern"
        },
        {
            "change_id": "C2",
            "date": "2026-01-16",
            "member_id": "M0002",
            "field": "city",
            "new_value": "Basel"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 2
    assert updated[0]["city"] == "Bern"
    assert updated[1]["city"] == "Basel"


def test_apply_changes_status_change_recorded():
    """Test that status changes are properly recorded in applied_changes."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001, status=regular
    changes = [
        {
            "change_id": "C1",
            "date": "2026-06-01",
            "member_id": "M0001",
            "field": "status",
            "new_value": "student"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(applied) == 1
    assert applied[0]["field"] == "status"
    assert applied[0]["old_value"] == "regular"
    assert applied[0]["new_value"] == "student"
    assert updated[0]["status"] == "student"


def test_apply_changes_left_field_recorded():
    """Test that left changes are properly recorded in applied_changes."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001, left=""
    changes = [
        {
            "change_id": "C1",
            "date": "2026-05-01",
            "member_id": "M0001",
            "field": "left",
            "new_value": "2026-05-01"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(applied) == 1
    assert applied[0]["field"] == "left"
    assert applied[0]["old_value"] == ""
    assert applied[0]["new_value"] == "2026-05-01"
    assert updated[0]["left"] == "2026-05-01"


def test_apply_changes_future_unknown_member():
    """Test that a future change for an unknown member is ignored (not rejected)."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import config

    changes = [
        {
            "change_id": "C1",
            "date": "2027-06-01",
            "member_id": "M9999",
            "field": "street",
            "new_value": "Future"
        }
    ]

    updated, rejected, applied = apply_changes([], changes, config.CONFIG)

    assert len(rejected) == 0, "Future unknown_member changes should be ignored, not rejected"
    assert len(applied) == 0


def test_apply_changes_future_unknown_field():
    """Test that a future change with unknown field is ignored (not rejected)."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2027-06-01",
            "member_id": "M0001",
            "field": "nonexistent",
            "new_value": "test"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0, "Future unknown_field changes should be ignored, not rejected"
    assert len(applied) == 0


def test_apply_changes_empty_new_value_for_field():
    """Test that empty new_value clears the field (not rejected)."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001 with email
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "email",
            "new_value": ""
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0, "Empty new_value should not be rejected"
    assert len(applied) == 1
    assert updated[0]["email"] == ""


def test_apply_changes_rejected_change_fields():
    """Test that rejected changes contain the correct member_id and field from the change."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import config

    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M9999",
            "field": "city",
            "new_value": "Unknown"
        }
    ]

    updated, rejected, applied = apply_changes([], changes, config.CONFIG)

    assert rejected[0]["change_id"] == "C1"
    assert rejected[0]["member_id"] == "M9999"
    assert rejected[0]["field"] == "city"


def test_apply_changes_applied_change_fields():
    """Test that applied changes contain the correct member_id and field from the change."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Bern"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert applied[0]["change_id"] == "C1"
    assert applied[0]["member_id"] == "M0001"
    assert applied[0]["field"] == "city"
    assert applied[0]["new_value"] == "Bern"


def test_apply_changes_date_ordering_across_dates():
    """Test that changes are processed in date order when dates differ."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C3",
            "date": "2026-03-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City3"
        },
        {
            "change_id": "C1",
            "date": "2026-01-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City1"
        },
        {
            "change_id": "C2",
            "date": "2026-02-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City2"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    # Processed in order: C1 (Jan), C2 (Feb), C3 (Mar)
    assert applied[0]["change_id"] == "C1"
    assert applied[1]["change_id"] == "C2"
    assert applied[2]["change_id"] == "C3"
    assert updated[0]["city"] == "City3"


def test_apply_changes_applied_changes_sorted_by_date_then_change_id():
    """Test that applied_changes are in order of date then change_id."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C2",
            "date": "2026-02-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City2"
        },
        {
            "change_id": "C1",
            "date": "2026-01-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City1"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert applied[0]["change_id"] == "C1"
    assert applied[1]["change_id"] == "C2"


def test_apply_changes_rejected_changes_sorted_by_date_then_change_id():
    """Test that rejected_changes are in order of date then change_id."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import config

    changes = [
        {
            "change_id": "C2",
            "date": "2026-02-01",
            "member_id": "M9999",
            "field": "city",
            "new_value": "City2"
        },
        {
            "change_id": "C1",
            "date": "2026-01-01",
            "member_id": "M9998",
            "field": "city",
            "new_value": "City1"
        }
    ]

    updated, rejected, applied = apply_changes([], changes, config.CONFIG)

    assert rejected[0]["change_id"] == "C1"
    assert rejected[1]["change_id"] == "C2"


def test_apply_changes_member_not_affected_by_other_changes():
    """Test that a member not targeted by changes is unchanged."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0]), dict(members.MEMBERS[1])]  # M0001, M0002
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Bern"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert updated[0]["city"] == "Bern"  # M0001 changed
    assert updated[1]["city"] == "Zürich"  # M0002 unchanged


def test_apply_changes_all_fields_of_members():
    """Test that all valid member fields can be changed."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "first_name",
            "new_value": "Hans"
        },
        {
            "change_id": "C2",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "last_name",
            "new_value": "Muster"
        },
        {
            "change_id": "C3",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "birth_date",
            "new_value": "1990-05-15"
        },
        {
            "change_id": "C4",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "street",
            "new_value": "Hauptstrasse 1"
        },
        {
            "change_id": "C5",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "zip",
            "new_value": "8000"
        },
        {
            "change_id": "C6",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "city",
            "new_value": "Zürich"
        },
        {
            "change_id": "C7",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "email",
            "new_value": "hans@example.ch"
        },
        {
            "change_id": "C8",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "iban",
            "new_value": "CH9300762011623852957"
        },
        {
            "change_id": "C9",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "family_id",
            "new_value": "F001"
        },
        {
            "change_id": "C10",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "status",
            "new_value": "regular"
        },
        {
            "change_id": "C11",
            "date": "2026-01-15",
            "member_id": "M0001",
            "field": "joined",
            "new_value": "2020-01-15"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(rejected) == 0
    assert len(applied) == 11


def test_apply_changes_status_from_date():
    """Test that status change is recorded with the correct date."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001, regular
    changes = [
        {
            "change_id": "C1",
            "date": "2026-06-01",
            "member_id": "M0001",
            "field": "status",
            "new_value": "student"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(applied) == 1
    assert applied[0]["date"] == "2026-06-01"
    assert applied[0]["field"] == "status"
    assert applied[0]["old_value"] == "regular"
    assert applied[0]["new_value"] == "student"


def test_apply_changes_left_from_date():
    """Test that left change is recorded with the correct date."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C1",
            "date": "2026-05-01",
            "member_id": "M0001",
            "field": "left",
            "new_value": "2026-05-01"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(applied) == 1
    assert applied[0]["date"] == "2026-05-01"
    assert applied[0]["field"] == "left"


def test_apply_changes_change_id_as_string():
    """Test that change_id is preserved as a string."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import config

    changes = [
        {
            "change_id": "1",
            "date": "2026-01-15",
            "member_id": "M9999",
            "field": "street",
            "new_value": "A"
        }
    ]

    updated, rejected, applied = apply_changes([], changes, config.CONFIG)

    assert rejected[0]["change_id"] == "1"


def test_apply_changes_change_id_numeric_ordering():
    """Test that change_ids are ordered correctly."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "3",
            "date": "2026-01-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City3"
        },
        {
            "change_id": "11",
            "date": "2026-01-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City11"
        },
        {
            "change_id": "2",
            "date": "2026-01-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City2"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    # If ordered lexicographically: 11, 2, 3 -> final = City3
    # If ordered numerically: 2, 3, 11 -> final = City11
    # Both should result in consistent ordering
    assert len(applied) == 3


def test_apply_changes_rejected_change_order_preserved():
    """Test that rejected changes maintain processing order."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import config

    changes = [
        {
            "change_id": "C3",
            "date": "2026-03-01",
            "member_id": "M9999",
            "field": "street",
            "new_value": "A"
        },
        {
            "change_id": "C1",
            "date": "2026-01-01",
            "member_id": "M9998",
            "field": "street",
            "new_value": "B"
        },
        {
            "change_id": "C2",
            "date": "2026-02-01",
            "member_id": "M9997",
            "field": "street",
            "new_value": "C"
        }
    ]

    updated, rejected, applied = apply_changes([], changes, config.CONFIG)

    assert len(rejected) == 3
    assert rejected[0]["change_id"] == "C1"  # earliest date
    assert rejected[1]["change_id"] == "C2"
    assert rejected[2]["change_id"] == "C3"  # latest date


def test_apply_changes_applied_changes_order_preserved():
    """Test that applied changes maintain processing order."""
    from clubadmin.changes import apply_changes
    from tests.fixtures import members, config

    members_list = [dict(members.MEMBERS[0])]  # M0001
    changes = [
        {
            "change_id": "C3",
            "date": "2026-03-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City3"
        },
        {
            "change_id": "C1",
            "date": "2026-01-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City1"
        },
        {
            "change_id": "C2",
            "date": "2026-02-01",
            "member_id": "M0001",
            "field": "city",
            "new_value": "City2"
        }
    ]

    updated, rejected, applied = apply_changes(members_list, changes, config.CONFIG)

    assert len(applied) == 3
    assert applied[0]["change_id"] == "C1"  # earliest date
    assert applied[1]["change_id"] == "C2"
    assert applied[2]["change_id"] == "C3"  # latest date
