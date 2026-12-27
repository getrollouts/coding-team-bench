"""Tests for T16: Report (F-70)."""
from collections import Counter
from clubadmin.report import generate_report
from clubadmin.data_types import Report


def _make_member(member_id="M0001", status="regular", birth_date="1990-01-01",
                 joined="2020-01-01", left=""):
    return {
        "member_id": member_id,
        "status": status,
        "birth_date": birth_date,
        "joined": joined,
        "left": left,
    }


def _make_fee(fee_id="F001", member_id="M0001", year=2026, fee=100.0):
    return {
        "fee_id": fee_id,
        "member_id": member_id,
        "year": year,
        "fee": fee,
    }


def _make_allocation(alloc_id="A001", member_id="M0001", rule="R-40",
                     amount=100.0, item_kind="fee", item_year=2026):
    return {
        "alloc_id": alloc_id,
        "member_id": member_id,
        "rule": rule,
        "amount": amount,
        "item_kind": item_kind,
        "item_year": item_year,
    }


def _make_open_item(oi_id="OI001", member_id="M0001", year=2026, amount_open=50.0,
                    kind="fee"):
    return {
        "oi_id": oi_id,
        "member_id": member_id,
        "year": year,
        "amount_open": amount_open,
        "kind": kind,
    }


def _make_journal(j_id="J001", debit="", credit="", amount=100.0):
    return {
        "j_id": j_id,
        "debit": debit,
        "credit": credit,
        "amount": amount,
    }


def _make_config(today="2026-12-15", year=2026):
    return {"today": today, "year": year}


def run_tests():
    """Run all tests."""
    test_members_total()
    test_members_by_class_honorary()
    test_members_by_class_youth()
    test_members_by_class_student()
    test_members_by_class_pensioner()
    test_members_by_class_adult()
    test_members_by_class_passive()
    test_joined_in_year()
    test_left_in_year()
    test_fees_billed()
    test_fees_collected()
    test_open_total()
    test_open_previous_years()
    test_event_income()
    test_unassigned_receipts()
    test_donations()
    return True


def test_members_total():
    """Test members_total counts members on today."""
    members = [
        _make_member("M001", joined="2020-01-01"),
        _make_member("M002", joined="2027-01-01"),
        _make_member("M003", joined="2020-01-01", left="2025-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_total == 1, f"Expected 1, got {report.members_total}"


def test_members_by_class_honorary():
    """Test honorary classification."""
    members = [
        _make_member("M001", status="honorary"),
        _make_member("M002", status="regular"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["honorary"] == 1


def test_members_by_class_youth():
    """Test youth classification (age < 18)."""
    members = [
        _make_member("M001", birth_date="2015-01-01"),
        _make_member("M002", birth_date="2005-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["youth"] == 1


def test_members_by_class_student():
    """Test student classification."""
    members = [
        _make_member("M001", status="student", birth_date="1990-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["student"] == 1


def test_members_by_class_pensioner():
    """Test pensioner classification."""
    members = [
        _make_member("M001", status="pensioner", birth_date="1950-01-01"),
        _make_member("M002", status="regular", birth_date="1950-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["pensioner"] == 2


def test_members_by_class_adult():
    """Test adult classification."""
    members = [
        _make_member("M001", status="regular", birth_date="1990-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["adult"] == 1


def test_members_by_class_passive():
    """Test passive classification."""
    members = [
        _make_member("M001", status="passive"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["passive"] == 1


def test_joined_in_year():
    """Test joined_in_year counts members who joined in the given year."""
    members = [
        _make_member("M001", joined="2026-01-01"),
        _make_member("M002", joined="2025-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.joined_in_year == 1


def test_left_in_year():
    """Test left_in_year counts members who left in the given year."""
    members = [
        _make_member("M001", joined="2020-01-01", left="2026-01-01"),
        _make_member("M002", joined="2020-01-01", left="2025-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.left_in_year == 1


def test_fees_billed():
    """Test fees_billed sums fees for the given year."""
    fees = [
        _make_fee("F001", year=2026, fee=100.0),
        _make_fee("F002", year=2025, fee=200.0),
    ]
    config = _make_config()
    report = generate_report([], fees, [], [], [], [], config, config["today"], config["year"])
    assert report.fees_billed == 100.0


def test_fees_collected():
    """Test fees_collected sums allocations for fee items of the given year."""
    allocations = [
        _make_allocation("A001", rule="R-40", amount=100.0, item_kind="fee", item_year=2026),
        _make_allocation("A002", rule="R-40", amount=200.0, item_kind="fee", item_year=2025),
        _make_allocation("A003", rule="R-40", amount=50.0, item_kind="event", item_year=2026),
    ]
    config = _make_config()
    report = generate_report([], [], allocations, [], [], [], config, config["today"], config["year"])
    assert report.fees_collected == 100.0


def test_open_total():
    """Test open_total sums amount_open > 0."""
    open_items = [
        _make_open_item("OI001", amount_open=50.0),
        _make_open_item("OI002", amount_open=0.0),
        _make_open_item("OI003", amount_open=100.0),
    ]
    config = _make_config()
    report = generate_report([], [], [], [], open_items, [], config, config["today"], config["year"])
    assert report.open_total == 150.0


def test_open_previous_years():
    """Test open_previous_years sums amount_open > 0 for years != year."""
    open_items = [
        _make_open_item("OI001", year=2026, amount_open=50.0),
        _make_open_item("OI002", year=2025, amount_open=100.0),
    ]
    config = _make_config()
    report = generate_report([], [], [], [], open_items, [], config, config["today"], config["year"])
    assert report.open_previous_years == 100.0


def test_event_income():
    """Test event_income is credit - debit of account 3200."""
    journal = [
        _make_journal("J001", credit="3200", amount=200.0),
        _make_journal("J002", debit="3200", amount=50.0),
        _make_journal("J003", credit="3100", amount=100.0),
    ]
    config = _make_config()
    report = generate_report([], [], [], [], [], journal, config, config["today"], config["year"])
    assert report.event_income == 150.0


def test_unassigned_receipts():
    """Test unassigned_receipts is credit - debit of account 2100."""
    journal = [
        _make_journal("J001", credit="2100", amount=300.0),
        _make_journal("J002", debit="2100", amount=50.0),
    ]
    config = _make_config()
    report = generate_report([], [], [], [], [], journal, config, config["today"], config["year"])
    assert report.unassigned_receipts == 250.0


def test_donations():
    """Test donations is credit - debit of account 3300."""
    journal = [
        _make_journal("J001", credit="3300", amount=200.0),
        _make_journal("J002", debit="3300", amount=50.0),
    ]
    config = _make_config()
    report = generate_report([], [], [], [], [], journal, config, config["today"], config["year"])
    assert report.donations == 150.0


if __name__ == "__main__":
    run_tests()
