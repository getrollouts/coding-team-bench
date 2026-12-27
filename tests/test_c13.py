"""Tests for C13: report.json members_by_class includes passive."""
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


def _make_config(today="2026-12-15", year=2026):
    return {"today": today, "year": year}


def run_tests():
    """Run all tests."""
    test_passive_in_members_by_class()
    test_passive_not_counted_as_adult()
    test_passive_not_counted_as_youth()
    test_passive_status_change_to_passive()
    test_passive_status_change_from_passive()
    test_passive_left_before_today_not_counted()
    test_passive_joined_after_today_not_counted()
    test_members_total_includes_passive()
    test_passive_class_in_report_output()
    test_mixed_classes_including_passive()
    return True


def test_passive_in_members_by_class():
    """Test that passive members are counted in members_by_class['passive']."""
    members = [
        _make_member("M001", status="passive"),
        _make_member("M002", status="passive"),
        _make_member("M003", status="regular"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["passive"] == 2, f"Expected 2, got {report.members_by_class['passive']}"


def test_passive_not_counted_as_adult():
    """Test that a passive member is not classified as adult."""
    members = [
        _make_member("M001", status="passive", birth_date="1990-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["passive"] == 1
    assert report.members_by_class["adult"] == 0


def test_passive_not_counted_as_youth():
    """Test that a passive member is not classified as youth regardless of age."""
    members = [
        _make_member("M001", status="passive", birth_date="2010-06-15"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["passive"] == 1
    assert report.members_by_class["youth"] == 0


def test_passive_status_change_to_passive():
    """Test that a status change to passive works correctly."""
    members = [
        _make_member("M001", status="regular", birth_date="1990-01-01", joined="2020-01-01"),
    ]
    config = _make_config()
    # After applying changes, M001 becomes passive
    members[0]["status"] = "passive"
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["passive"] == 1
    assert report.members_by_class["adult"] == 0


def test_passive_status_change_from_passive():
    """Test that a status change from passive back to regular works."""
    members = [
        _make_member("M001", status="passive", birth_date="1990-01-01", joined="2020-01-01"),
    ]
    config = _make_config()
    # After applying changes, M001 goes back to regular (adult)
    members[0]["status"] = "regular"
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    # regular status with age >= 18 should be classified as adult
    assert report.members_by_class["adult"] == 1
    assert report.members_by_class["passive"] == 0


def test_passive_left_before_today_not_counted():
    """Test that a passive member who left before today is not counted."""
    members = [
        _make_member("M001", status="passive", joined="2020-01-01", left="2025-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["passive"] == 0
    assert report.members_total == 0


def test_passive_joined_after_today_not_counted():
    """Test that a passive member who joins after today is not counted."""
    members = [
        _make_member("M001", status="passive", joined="2027-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_by_class["passive"] == 0
    assert report.members_total == 0


def test_members_total_includes_passive():
    """Test that members_total counts passive members."""
    members = [
        _make_member("M001", status="passive"),
        _make_member("M002", status="passive"),
        _make_member("M003", status="honorary"),
        _make_member("M004", status="regular", birth_date="1990-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_total == 4
    assert report.members_by_class["passive"] == 2


def test_passive_class_in_report_output():
    """Test that the report output contains the passive key in members_by_class."""
    members = [
        _make_member("M001", status="passive"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert "passive" in report.members_by_class
    assert isinstance(report.members_by_class, dict)


def test_mixed_classes_including_passive():
    """Test report with a mix of all classes including passive."""
    members = [
        _make_member("M001", status="adult", birth_date="1990-01-01"),
        _make_member("M002", status="youth", birth_date="2010-06-15"),
        _make_member("M003", status="student", birth_date="1990-01-01"),
        _make_member("M004", status="pensioner", birth_date="1950-01-01"),
        _make_member("M005", status="honorary"),
        _make_member("M006", status="passive"),
        _make_member("M007", status="passive", birth_date="2000-01-01"),
    ]
    config = _make_config()
    report = generate_report(members, [], [], [], [], [], config, config["today"], config["year"])
    assert report.members_total == 7
    assert report.members_by_class["adult"] == 1
    assert report.members_by_class["youth"] == 1
    assert report.members_by_class["student"] == 1
    assert report.members_by_class["pensioner"] == 1
    assert report.members_by_class["honorary"] == 1
    assert report.members_by_class["passive"] == 2


if __name__ == "__main__":
    run_tests()
