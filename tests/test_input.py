"""Tests for the input reading module."""
import os
import tempfile
import json
import csv
from src.input import read_config, read_members, read_member_changes, read_discounts


def test_read_config():
    """Test reading config.json."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_data = {
            "year": 2026,
            "today": "2026-12-15",
            "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
            "family_cap": 260,
            "due_date": "2026-03-31",
            "collection_date": "2027-01-15",
            "creditor": {"name": "SC Example", "iban": "CH9300762011623852957", "creditor_id": "CH12ZZZ00000012345"},
            "return_fee": 5,
            "reminder_fees": {"1": 0, "2": 10, "3": 20},
        }
        with open(os.path.join(tmpdir, "config.json"), "w") as f:
            json.dump(config_data, f)
        config = read_config(tmpdir)
        assert config.year == 2026
        assert config.today == "2026-12-15"
        assert config.fees["adult"] == 120
        assert config.family_cap == 260


def test_read_members():
    """Test reading members.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["member_id", "first_name", "last_name", "birth_date",
                             "street", "zip", "city", "email", "iban",
                             "family_id", "status", "joined", "left"])
            writer.writerow(["M0001", "Alice", "Smith", "1980-01-01",
                             "Street 1", "1000", "City1", "alice@example.ch",
                             "CH123", "F001", "regular", "2020-01-01", ""])
        members = read_members(tmpdir)
        assert len(members) == 1
        assert members[0].member_id == "M0001"
        assert members[0].first_name == "Alice"
        assert members[0].status == "regular"


def test_read_member_changes_empty():
    """Test reading member_changes.csv when file does not exist."""
    with tempfile.TemporaryDirectory() as tmpdir:
        changes = read_member_changes(tmpdir)
        assert changes == []


def test_read_member_changes():
    """Test reading member_changes.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        with open(os.path.join(tmpdir, "member_changes.csv"), "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["change_id", "date", "member_id", "field", "new_value"])
            writer.writerow(["1", "2026-01-01", "M0001", "status", "student"])
        changes = read_member_changes(tmpdir)
        assert len(changes) == 1
        assert changes[0].change_id == "1"
        assert changes[0].field == "status"


def test_read_discounts_empty():
    """Test reading discounts.csv when file does not exist."""
    with tempfile.TemporaryDirectory() as tmpdir:
        discounts = read_discounts(tmpdir)
        assert discounts == []


def test_read_discounts():
    """Test reading discounts.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        with open(os.path.join(tmpdir, "discounts.csv"), "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["member_id", "year", "percent"])
            writer.writerow(["M0001", "2026", "10"])
        discounts = read_discounts(tmpdir)
        assert len(discounts) == 1
        assert discounts[0]["member_id"] == "M0001"
        assert discounts[0]["percent"] == 10.0
