#!/usr/bin/env python3
"""Tests for payment matching module."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date
from kasse.models import Member, BankPayment, Family
from kasse.matching import (
    normalize_name,
    extract_member_id_from_reference,
    extract_family_name_from_reference,
    match_all_payments,
)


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


def create_payment(date_str, amount, sender, reference):
    """Helper to create a BankPayment."""
    return BankPayment(
        date=date.fromisoformat(date_str),
        amount=amount,
        sender=sender,
        reference=reference,
    )


def test_normalize_name_basic():
    """Basic name normalization."""
    assert normalize_name("Sandra Meier") == "sandra meier"


def test_normalize_name_remove_accents():
    """Remove accents from names."""
    result = normalize_name("Claudia Müller")
    assert "mueller" in result or "muller" in result.lower(), f"Got: {result}"


def test_normalize_name_remove_titles():
    """Remove title prefixes like Hr., Fr."""
    result = normalize_name("Hr. Weber")
    assert "weber" in result and "hr" not in result, f"Got: {result}"


def test_normalize_name_lowercase():
    """Names should be lowercased."""
    result = normalize_name("JOHN DOE")
    assert result == "john doe", f"Got: {result}"


def test_extract_member_id_from_reference():
    """Extract member ID from reference."""
    result = extract_member_id_from_reference("Beitrag 2026 M005")
    assert result == "M005", f"Got: {result}"


def test_extract_member_id_from_reference_m014():
    """Extract M014 from reference."""
    result = extract_member_id_from_reference("M014 Beitrag")
    assert result == "M014", f"Got: {result}"


def test_extract_member_id_from_reference_no_match():
    """No member ID in reference."""
    result = extract_member_id_from_reference("Jahresbeitrag")
    assert result == "", f"Got: {result}"


def test_extract_family_name_from_reference():
    """Extract family name from reference."""
    result = extract_family_name_from_reference("Mitgliederbeitrag Familie Huber 2026")
    assert result == "Huber", f"Got: {result}"


def test_extract_family_name_from_reference_familie_steiner():
    """Extract family name from reference."""
    result = extract_family_name_from_reference("Familie Steiner")
    assert result == "Steiner", f"Got: {result}"


def test_extract_family_name_from_reference_no_match():
    """No family name in reference."""
    result = extract_family_name_from_reference("Jahresbeitrag")
    assert result == "", f"Got: {result}"


def test_match_payment_by_member_id():
    """Match payment by member ID in reference."""
    members = [create_member("M005", "Marco Bianchi", "1990-01-17", "2019-08-20", None, "regular")]
    families = []
    payment = create_payment("2026-01-20", 120.0, "Marco Bianchi", "Beitrag 2026 M005")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].member_id == "M005"
    assert matched[0].family_id is None


def test_match_payment_by_name():
    """Match payment by name."""
    members = [create_member("M006", "Sandra Meier", "1957-09-02", "2003-01-01", None, "pensioner")]
    families = []
    payment = create_payment("2026-02-03", 80.0, "S. Meier", "Jahresbeitrag")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].member_id == "M006"


def test_match_payment_family_reference():
    """Match payment to family via Familie X reference."""
    members = [
        create_member("M001", "Anna Huber", "1984-03-12", "2015-02-01", "F01", "regular"),
        create_member("M002", "Thomas Huber", "1982-07-30", "2015-02-01", "F01", "regular"),
    ]
    families = [Family(family_id="F01", members=members)]
    payment = create_payment("2026-01-15", 260.0, "Thomas Huber", "Mitgliederbeitrag Familie Huber 2026")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].family_id == "F01"


def test_match_payment_unmatched_donation():
    """Unmatched payment (donation) should not be matched."""
    members = [create_member("M001", "Test", "1990-01-01", "2020-01-01", None, "regular")]
    families = []
    payment = create_payment("2026-04-18", 50.0, "R. Kunz", "Spende Grillfest")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(unmatched) == 1
    assert len(matched) == 0


def test_match_payment_unmatched_kuchenstand():
    """Unmatched payment (Kuchenstand) should not be matched."""
    members = [create_member("M001", "Test", "1990-01-01", "2020-01-01", None, "regular")]
    families = []
    payment = create_payment("2026-09-14", 35.0, "Sammelkonto Kuchenverkauf", "Kuchenstand Dorffest")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(unmatched) == 1
    assert len(matched) == 0


def test_match_payment_reversed_name():
    """Match payment with reversed name order."""
    members = [create_member("M019", "Kevin Baumann", "2010-03-03", "2026-06-30", None, "regular")]
    families = []
    payment = create_payment("2026-06-12", 60.0, "Baumann Kevin", "Beitrag")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].member_id == "M019"


def test_match_payment_family_zimmermann():
    """Match payment to F03 via last name + family reference."""
    members = [
        create_member("M020", "Peter Zimmermann", "1972-01-08", "2011-04-01", "F03", "regular"),
        create_member("M021", "Sabine Zimmermann", "1974-09-25", "2011-04-01", "F03", "regular"),
        create_member("M022", "Tim Zimmermann", "2006-08-01", "2014-04-01", "F03", "student"),
    ]
    families = [Family(family_id="F03", members=members)]
    payment = create_payment("2026-10-02", 100.0, "Zimmermann", "Familie Zimmermann Teilzahlung")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].family_id == "F03"


def test_match_payment_split_payment():
    """Match split payments for same member."""
    members = [create_member("M007", "Jonas Keller", "2003-04-25", "2022-09-01", None, "student")]
    families = []
    payment1 = create_payment("2026-02-10", 40.0, "Jonas Keller", "Beitrag Teil 1")
    payment2 = create_payment("2026-03-10", 40.0, "Jonas Keller", "Beitrag Teil 2")
    matched, unmatched = match_all_payments([payment1, payment2], members, families)
    assert len(matched) == 2
    assert all(m.member_id == "M007" for m in matched)


def test_match_payment_hr_weber():
    """Match Hr. Weber to Urs Weber."""
    members = [create_member("M015", "Urs Weber", "1955-04-30", "1990-03-01", None, "pensioner")]
    families = []
    payment = create_payment("2026-04-02", 80.0, "Hr. Weber", "Beitrag Urs")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].member_id == "M015"


def test_match_payment_mueller_muller():
    """Match Claudia Mueller (without umlaut) to Claudia Mueller (with umlaut)."""
    members = [create_member("M012", "Claudia Müller", "1988-10-03", "2017-01-10", None, "regular")]
    families = []
    payment = create_payment("2026-03-01", 120.0, "Claudia Mueller", "Mitgliederbeitrag")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].member_id == "M012"


def test_match_payment_schmidt_schmid():
    """Match Fabienne Schmidt (typo) to Fabienne Schmid."""
    members = [create_member("M014", "Fabienne Schmid", "2001-08-08", "2023-02-01", None, "student")]
    families = []
    payment = create_payment("2026-03-22", 60.0, "Fabienne Schmidt", "M014 Beitrag")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].member_id == "M014"


def test_match_payment_p_steiner_family():
    """Match P. Steiner to family F02."""
    members = [
        create_member("M009", "Laura Steiner", "2009-02-14", "2024-03-01", "F02", "regular"),
        create_member("M010", "Patrick Steiner", "1976-10-19", "2024-03-01", "F02", "regular"),
    ]
    families = [Family(family_id="F02", members=members)]
    payment = create_payment("2026-02-14", 180.0, "P. Steiner", "Familie Steiner")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].family_id == "F02"


def test_match_payment_sabine_zimmermann_rest_familie():
    """Match Sabine Zimmermann payment to family F03."""
    members = [
        create_member("M020", "Peter Zimmermann", "1972-01-08", "2011-04-01", "F03", "regular"),
        create_member("M021", "Sabine Zimmermann", "1974-09-25", "2011-04-01", "F03", "regular"),
        create_member("M022", "Tim Zimmermann", "2006-08-01", "2014-04-01", "F03", "student"),
    ]
    families = [Family(family_id="F03", members=members)]
    payment = create_payment("2026-11-03", 100.0, "Sabine Zimmermann", "Rest Familie")
    matched, unmatched = match_all_payments([payment], members, families)
    assert len(matched) == 1
    assert matched[0].family_id == "F03"
