#!/usr/bin/env python3
"""Tests for family cap calculation."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date
from kasse.models import Member, Family
from kasse.fees import calculate_family_fee, calculate_all_fees


def create_member(member_id, name, birth_date, joined, family_id, status):
    """Helper to create a Member object."""
    return Member(
        member_id=member_id,
        name=name,
        birth_date=date.fromisoformat(birth_date),
        address="Test Address",
        email="test@example.com",
        joined=date.fromisoformat(joined),
        family_id=family_id,
        status=status,
    )


def test_f01_family_cap():
    """F01 (Huber): 120+120+60+60=360, capped at 260."""
    members = [
        create_member("M001", "Anna Huber", "1984-03-12", "2015-02-01", "F01", "regular"),
        create_member("M002", "Thomas Huber", "1982-07-30", "2015-02-01", "F01", "regular"),
        create_member("M003", "Lea Huber", "2012-05-09", "2018-03-15", "F01", "regular"),
        create_member("M004", "Nico Huber", "2015-11-21", "2021-04-01", "F01", "regular"),
    ]
    family = Family(family_id="F01", members=members)
    family_total, individual_owed = calculate_family_fee(family, 2026)
    
    assert family_total == 260.0, f"Expected family total 260.0, got {family_total}"
    
    # Individual fees: 120+120+60+60=360, capped at 260
    # Proportional: 120/360*260=86.67, 120/360*260=86.67, 60/360*260=43.33, 60/360*260=43.33
    expected_individual = {
        "M001": round(120.0 / 360.0 * 260.0, 2),
        "M002": round(120.0 / 360.0 * 260.0, 2),
        "M003": round(60.0 / 360.0 * 260.0, 2),
        "M004": round(60.0 / 360.0 * 260.0, 2),
    }
    for mid, expected_fee in expected_individual.items():
        actual_fee = individual_owed.get(mid)
        assert actual_fee == expected_fee, f"{mid}: expected {expected_fee}, got {actual_fee}"


def test_f02_family_no_cap():
    """F02 (Steiner): 60+120=180, no cap."""
    members = [
        create_member("M009", "Laura Steiner", "2009-02-14", "2024-03-01", "F02", "regular"),
        create_member("M010", "Patrick Steiner", "1976-10-19", "2024-03-01", "F02", "regular"),
    ]
    family = Family(family_id="F02", members=members)
    family_total, individual_owed = calculate_family_fee(family, 2026)
    
    assert family_total == 180.0, f"Expected family total 180.0, got {family_total}"
    assert individual_owed["M009"] == 60.0, f"M009: expected 60.0, got {individual_owed['M009']}"
    assert individual_owed["M010"] == 120.0, f"M010: expected 120.0, got {individual_owed['M010']}"


def test_f03_family_cap():
    """F03 (Zimmermann): 120+120+80=320, capped at 260."""
    members = [
        create_member("M020", "Peter Zimmermann", "1972-01-08", "2011-04-01", "F03", "regular"),
        create_member("M021", "Sabine Zimmermann", "1974-09-25", "2011-04-01", "F03", "regular"),
        create_member("M022", "Tim Zimmermann", "2006-08-01", "2014-04-01", "F03", "student"),
    ]
    family = Family(family_id="F03", members=members)
    family_total, individual_owed = calculate_family_fee(family, 2026)
    
    assert family_total == 260.0, f"Expected family total 260.0, got {family_total}"
    
    # Individual fees: 120+120+80=320, capped at 260
    # Proportional: 120/320*260=97.50, 120/320*260=97.50, 80/320*260=65.00
    assert individual_owed["M020"] == 97.50, f"M020: expected 97.50, got {individual_owed['M020']}"
    assert individual_owed["M021"] == 97.50, f"M021: expected 97.50, got {individual_owed['M021']}"
    assert individual_owed["M022"] == 65.00, f"M022: expected 65.00, got {individual_owed['M022']}"


def test_calculate_all_fees():
    """Test calculate_all_fees with all example members."""
    members = [
        create_member("M001", "Anna Huber", "1984-03-12", "2015-02-01", "F01", "regular"),
        create_member("M002", "Thomas Huber", "1982-07-30", "2015-02-01", "F01", "regular"),
        create_member("M003", "Lea Huber", "2012-05-09", "2018-03-15", "F01", "regular"),
        create_member("M004", "Nico Huber", "2015-11-21", "2021-04-01", "F01", "regular"),
        create_member("M005", "Marco Bianchi", "1990-01-17", "2019-08-20", None, "regular"),
        create_member("M006", "Sandra Meier", "1957-09-02", "2003-01-01", None, "pensioner"),
        create_member("M007", "Jonas Keller", "2003-04-25", "2022-09-01", None, "student"),
        create_member("M008", "Ruth Brunner", "1948-12-11", "1975-05-01", None, "honorary"),
        create_member("M009", "Laura Steiner", "2009-02-14", "2024-03-01", "F02", "regular"),
        create_member("M010", "Patrick Steiner", "1976-10-19", "2024-03-01", "F02", "regular"),
        create_member("M011", "Beat Frei", "1979-06-06", "2026-08-15", None, "regular"),
        create_member("M012", "Claudia Müller", "1988-10-03", "2017-01-10", None, "regular"),
        create_member("M013", "Stefan Müller", "1993-02-27", "2020-05-05", None, "regular"),
        create_member("M014", "Fabienne Schmid", "2001-08-08", "2023-02-01", None, "student"),
        create_member("M015", "Urs Weber", "1955-04-30", "1990-03-01", None, "pensioner"),
        create_member("M016", "Mia Weber", "2008-12-31", "2022-01-15", None, "regular"),
        create_member("M017", "Daniel Graf", "1985-05-16", "2026-07-01", None, "regular"),
        create_member("M018", "Elena Rossi", "1995-12-02", "2021-06-01", None, "regular"),
        create_member("M019", "Kevin Baumann", "2010-03-03", "2026-06-30", None, "regular"),
        create_member("M020", "Peter Zimmermann", "1972-01-08", "2011-04-01", "F03", "regular"),
        create_member("M021", "Sabine Zimmermann", "1974-09-25", "2011-04-01", "F03", "regular"),
        create_member("M022", "Tim Zimmermann", "2006-08-01", "2014-04-01", "F03", "student"),
        create_member("M023", "Hans Fischer", "1944-07-14", "1968-01-01", None, "honorary"),
        create_member("M024", "Nadine Lehmann", "1991-11-11", "2018-09-01", None, "regular"),
    ]
    
    families = [
        Family(family_id="F01", members=[m for m in members if m.family_id == "F01"]),
        Family(family_id="F02", members=[m for m in members if m.family_id == "F02"]),
        Family(family_id="F03", members=[m for m in members if m.family_id == "F03"]),
    ]
    
    all_fees = calculate_all_fees(members, families, 2026)
    
    # Check some key values
    assert all_fees["M001"] == 120.0, f"M001: expected 120.0, got {all_fees['M001']}"
    assert all_fees["M008"] == 0.0, f"M008: expected 0.0, got {all_fees['M008']}"
    assert all_fees["M023"] == 0.0, f"M023: expected 0.0, got {all_fees['M023']}"
    assert all_fees["M005"] == 60.0, f"M005: expected 60.0, got {all_fees['M005']}"
    assert all_fees["M007"] == 40.0, f"M007: expected 40.0, got {all_fees['M007']}"
    assert all_fees["M011"] == 60.0, f"M011: expected 60.0, got {all_fees['M011']}"
    assert all_fees["M017"] == 60.0, f"M017: expected 60.0, got {all_fees['M017']}"
    assert all_fees["M014"] == 80.0, f"M014: expected 80.0, got {all_fees['M014']}"
