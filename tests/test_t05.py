"""Tests for ticket T05: Open items management (F-24)."""
import os
import sys
import csv
import tempfile

repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from clubadmin.data_types import Member, Config, FeeRecord, OpenItem
from clubadmin.open_items import create_open_items, write_open_items, _process_event_registrations, _compute_event_fee


def create_config(year=2026, today="2026-12-15", family_cap=260.0):
    """Create a test config."""
    return Config(
        year=year,
        today=today,
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=family_cap,
        due_date="2026-03-31",
        collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5,
        reminder_fees={"1": 0, "2": 10, "3": 20},
    )


def create_member(
    member_id="M0001",
    first_name="John",
    last_name="Doe",
    birth_date="1990-01-01",
    street="Main St",
    zip="1234",
    city="City",
    email="",
    iban="",
    family_id="",
    status="regular",
    joined="2020-01-01",
    left="",
):
    """Create a test member."""
    return Member(
        member_id=member_id,
        first_name=first_name,
        last_name=last_name,
        birth_date=birth_date,
        street=street,
        zip=zip,
        city=city,
        email=email,
        iban=iban,
        family_id=family_id,
        status=status,
        joined=joined,
        left=left,
    )


def test_fee_only():
    """Test that fee items are created from fee_records."""
    members = [create_member("M0001", joined="2020-01-01")]
    config = create_config()
    fee_records = [FeeRecord("M0001", 2026, "adult", "adult", 60, 60, 0, 0, 120)]
    open_items_prev = []

    items = create_open_items(members, config, fee_records, open_items_prev)

    assert len(items) == 1, f"Expected 1 item, got {len(items)}"
    item = items[0]
    assert item.member_id == "M0001"
    assert item.year == 2026
    assert item.kind == "fee"
    assert item.date == "2026-01-01"
    assert item.amount_original == 120
    assert item.amount_open == 120
    assert item.event_id is None


def test_prev_open_items():
    """Test that previous year open items are included."""
    members = [create_member("M0001", joined="2020-01-01")]
    config = create_config()
    fee_records = []
    open_items_prev = [
        {"member_id": "M0001", "year": "2025", "kind": "fee", "amount": "50.00"},
    ]

    items = create_open_items(members, config, fee_records, open_items_prev)

    assert len(items) == 1
    item = items[0]
    assert item.member_id == "M0001"
    assert item.year == 2025
    assert item.kind == "fee"
    assert item.date == "2025-01-01"
    assert item.amount_original == 50.0
    assert item.amount_open == 50.0


def test_prev_items_and_fee():
    """Test that prev items and fee items are both included and sorted."""
    members = [create_member("M0001", joined="2020-01-01")]
    config = create_config()
    fee_records = [FeeRecord("M0001", 2026, "adult", "adult", 60, 60, 0, 0, 120)]
    open_items_prev = [
        {"member_id": "M0001", "year": "2025", "kind": "fee", "amount": "50.00"},
    ]

    items = create_open_items(members, config, fee_records, open_items_prev)

    assert len(items) == 2
    # Older year first
    assert items[0].year == 2025
    assert items[1].year == 2026


def test_join_date_later_than_jan1():
    """Test that fee item date uses join date if later than 01-01."""
    members = [create_member("M0001", joined="2026-05-09")]
    config = create_config()
    fee_records = [FeeRecord("M0001", 2026, "adult", "adult", 60, 60, 0, 0, 120)]
    open_items_prev = []

    items = create_open_items(members, config, fee_records, open_items_prev)

    assert len(items) == 1
    assert items[0].date == "2026-05-09"


def test_no_fee_item_if_fee_zero():
    """Test that no fee item is created when fee is 0."""
    members = [create_member("M0001", joined="2020-01-01")]
    config = create_config()
    fee_records = [FeeRecord("M0001", 2026, "honorary", "honorary", 0, 0, 0, 0, 0)]
    open_items_prev = []

    items = create_open_items(members, config, fee_records, open_items_prev)

    assert len(items) == 0


def test_event_item_creation():
    """Test that event items are created from registrations."""
    members = [create_member("M0001", joined="2020-01-01")]
    config = create_config()
    fee_records = [FeeRecord("M0001", 2026, "adult", "adult", 60, 60, 0, 0, 120)]
    open_items_prev = []
    events = [{"event_id": "E001", "name": "Party", "date": "2026-06-01", "capacity": "100", "fee_member": "50.00", "fee_guest": "20.00", "deadline": "2026-05-01"}]
    registrations = [{"reg_id": "R001", "event_id": "E001", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""}]

    items = create_open_items(members, config, fee_records, open_items_prev, events=events, registrations=registrations)

    # Should have fee and event items
    assert len(items) == 2, f"Expected 2 items, got {len(items)}"
    # Fee before event (R-30 sorting)
    assert items[0].kind == "fee"
    assert items[1].kind == "event"
    assert items[1].member_id == "M0001"
    assert items[1].event_id == "E001"
    assert items[1].amount_original == 50.0


def test_event_sorting_fee_before_event():
    """Test that within a year, fee items come before event items (R-30)."""
    members = [create_member("M0001", joined="2020-01-01")]
    config = create_config()
    fee_records = [FeeRecord("M0001", 2026, "adult", "adult", 60, 60, 0, 0, 120)]
    open_items_prev = []
    events = [{"event_id": "E001", "name": "Party", "date": "2026-06-01", "capacity": "100", "fee_member": "50.00", "fee_guest": "20.00", "deadline": "2026-05-01"}]
    registrations = [{"reg_id": "R001", "event_id": "E001", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""}]

    items = create_open_items(members, config, fee_records, open_items_prev, events=events, registrations=registrations)

    assert items[0].kind == "fee"
    assert items[1].kind == "event"


def test_event_not_charged_future_event():
    """Test that future events (date > today) are not charged."""
    members = [create_member("M0001", joined="2020-01-01")]
    config = create_config(today="2026-05-01")  # Before event date
    fee_records = []
    open_items_prev = []
    events = [{"event_id": "E001", "name": "Party", "date": "2026-06-01", "capacity": "100", "fee_member": "50.00", "fee_guest": "20.00", "deadline": "2026-05-01"}]
    registrations = [{"reg_id": "R001", "event_id": "E001", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""}]

    items = create_open_items(members, config, fee_records, open_items_prev, events=events, registrations=registrations)

    # No event items because event is in the future
    event_items = [i for i in items if i.kind == "event"]
    assert len(event_items) == 0


def test_event_child_under_12():
    """Test that children under 12 pay 0 for events (R-71)."""
    members = [create_member("M0001", birth_date="2020-06-01", joined="2020-01-01")]  # 6 years old on event date
    config = create_config()
    fee_records = []
    open_items_prev = []
    events = [{"event_id": "E001", "name": "Party", "date": "2026-06-01", "capacity": "100", "fee_member": "50.00", "fee_guest": "20.00", "deadline": "2026-05-01"}]
    registrations = [{"reg_id": "R001", "event_id": "E001", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""}]

    items = create_open_items(members, config, fee_records, open_items_prev, events=events, registrations=registrations)

    # No event items because child under 12 pays 0
    event_items = [i for i in items if i.kind == "event"]
    assert len(event_items) == 0


def test_event_honorary_member():
    """Test that honorary members pay fee_member (R-71)."""
    members = [create_member("M0001", status="honorary", joined="2020-01-01")]
    config = create_config()
    fee_records = []
    open_items_prev = []
    events = [{"event_id": "E001", "name": "Party", "date": "2026-06-01", "capacity": "100", "fee_member": "50.00", "fee_guest": "20.00", "deadline": "2026-05-01"}]
    registrations = [{"reg_id": "R001", "event_id": "E001", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""}]

    items = create_open_items(members, config, fee_records, open_items_prev, events=events, registrations=registrations)

    event_items = [i for i in items if i.kind == "event"]
    assert len(event_items) == 1
    assert event_items[0].amount_original == 50.0


def test_event_waitlist_not_charged():
    """Test that waitlisted members are not charged."""
    members = [create_member(f"M{i:04d}", joined="2020-01-01") for i in range(1, 102)]  # 101 members
    config = create_config()
    fee_records = []
    open_items_prev = []
    events = [{"event_id": "E001", "name": "Party", "date": "2026-06-01", "capacity": "100", "fee_member": "50.00", "fee_guest": "20.00", "deadline": "2026-05-01"}]
    registrations = [{"reg_id": f"R{i:03d}", "event_id": "E001", "member_id": f"M{i:04d}", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""} for i in range(1, 102)]

    items = create_open_items(members, config, fee_records, open_items_prev, events=events, registrations=registrations)

    event_items = [i for i in items if i.kind == "event"]
    # Only 100 members should get event items (capacity is 100)
    assert len(event_items) == 100


def test_no_events_no_registrations():
    """Test that open_items works without events/registrations."""
    members = [create_member("M0001", joined="2020-01-01")]
    config = create_config()
    fee_records = [FeeRecord("M0001", 2026, "adult", "adult", 60, 60, 0, 0, 120)]
    open_items_prev = []

    items = create_open_items(members, config, fee_records, open_items_prev)

    assert len(items) == 1
    assert items[0].kind == "fee"


def test_multiple_kinds_sorting():
    """Test sorting of multiple kinds within a year (R-30)."""
    members = [create_member("M0001", joined="2020-01-01")]
    config = create_config()
    fee_records = [FeeRecord("M0001", 2026, "adult", "adult", 60, 60, 0, 0, 120)]
    open_items_prev = [
        {"member_id": "M0001", "year": "2025", "kind": "event", "amount": "30.00"},
    ]

    items = create_open_items(members, config, fee_records, open_items_prev)

    # 2025 event, 2026 fee
    assert len(items) == 2
    assert items[0].year == 2025
    assert items[0].kind == "event"
    assert items[1].year == 2026
    assert items[1].kind == "fee"


def test_write_open_items():
    """Test that open_items.csv is written correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        open_items = [
            OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0),
            OpenItem("M0001", 2026, "event", "2026-06-01", 50.0, 50.0, "E001"),
        ]
        write_open_items(open_items, tmpdir)

        output_path = os.path.join(tmpdir, "open_items.csv")
        assert os.path.exists(output_path)

        with open(output_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 2
        assert rows[0]["member_id"] == "M0001"
        assert rows[0]["kind"] == "fee"
        assert rows[0]["amount_original"] == "120.00"
        assert rows[0]["amount_open"] == "120.00"


def test_write_excludes_zero_open():
    """Test that items with amount_open = 0 are not written."""
    with tempfile.TemporaryDirectory() as tmpdir:
        open_items = [
            OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 0.0),
            OpenItem("M0001", 2026, "fee", "2026-01-01", 50.0, 50.0),
        ]
        write_open_items(open_items, tmpdir)

        output_path = os.path.join(tmpdir, "open_items.csv")
        with open(output_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 1
        assert rows[0]["amount_open"] == "50.00"


def test_compute_event_fee_regular_member():
    """Test fee for regular member."""
    member = create_member()
    event = {"date": "2026-06-01", "fee_member": "50.00", "fee_guest": "20.00"}
    fee = _compute_event_fee(member, event, "2026-12-15")
    assert fee == 50.0


def test_compute_event_fee_future_event():
    """Test that future events return 0."""
    member = create_member()
    event = {"date": "2027-06-01", "fee_member": "50.00", "fee_guest": "20.00"}
    fee = _compute_event_fee(member, event, "2026-12-15")
    assert fee == 0.0


def test_compute_event_fee_child_under_12():
    """Test that children under 12 pay 0."""
    member = create_member(birth_date="2020-06-01")  # 6 years old
    event = {"date": "2026-06-01", "fee_member": "50.00", "fee_guest": "20.00"}
    fee = _compute_event_fee(member, event, "2026-12-15")
    assert fee == 0.0


def test_compute_event_fee_honorary_member():
    """Test that honorary members pay fee_member."""
    member = create_member(status="honorary")
    event = {"date": "2026-06-01", "fee_member": "50.00", "fee_guest": "20.00"}
    fee = _compute_event_fee(member, event, "2026-12-15")
    assert fee == 50.0


def test_compute_event_fee_zero_fee():
    """Test that zero fee events return 0."""
    member = create_member()
    event = {"date": "2026-06-01", "fee_member": "0.00", "fee_guest": "0.00"}
    fee = _compute_event_fee(member, event, "2026-12-15")
    assert fee == 0.0


def run_test():
    """Run all T05 tests."""
    test_fee_only()
    test_prev_open_items()
    test_prev_items_and_fee()
    test_join_date_later_than_jan1()
    test_no_fee_item_if_fee_zero()
    test_event_item_creation()
    test_event_sorting_fee_before_event()
    test_event_not_charged_future_event()
    test_event_child_under_12()
    test_event_honorary_member()
    test_event_waitlist_not_charged()
    test_no_events_no_registrations()
    test_multiple_kinds_sorting()
    test_write_open_items()
    test_write_excludes_zero_open()
    test_compute_event_fee_regular_member()
    test_compute_event_fee_future_event()
    test_compute_event_fee_child_under_12()
    test_compute_event_fee_honorary_member()
    test_compute_event_fee_zero_fee()
    print("All T05 tests passed.")


if __name__ == "__main__":
    run_test()
