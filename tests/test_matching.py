"""Tests for payment matching (matching.py - dev-c)."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import date
from decimal import Decimal
from kasse.models import Member, Payment
from kasse import matching


def create_member(member_id, name, birth_date, joined, family_id, status):
    """Helper to create a Member."""
    return Member(
        member_id=member_id,
        name=name,
        birth_date=date.fromisoformat(birth_date),
        address="Test Address",
        email="test@example.ch",
        joined=date.fromisoformat(joined),
        family_id=family_id,
        status=status,
    )


def create_payment(payment_date, amount, sender, reference):
    """Helper to create a Payment."""
    return Payment(
        date=date.fromisoformat(payment_date),
        amount=Decimal(str(amount)),
        sender=sender,
        reference=reference,
    )


def test_match_by_member_id_in_reference():
    """Payment with member ID in reference matches that member."""
    members = [create_member("M005", "Marco Bianchi", "1990-01-17", "2019-08-20", None, "regular")]
    payment = create_payment("2026-01-20", 120.00, "Marco Bianchi", "Beitrag 2026 M005")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M005"], f"Expected ['M005'], got {result}"


def test_match_by_family_name_in_reference():
    """Payment with 'Familie Huber' in reference matches all F01 members."""
    members = [
        create_member("M001", "Anna Huber", "1984-03-12", "2015-02-01", "F01", "regular"),
        create_member("M002", "Thomas Huber", "1982-07-30", "2015-02-01", "F01", "regular"),
        create_member("M003", "Lea Huber", "2012-05-09", "2018-03-15", "F01", "regular"),
        create_member("M004", "Nico Huber", "2015-11-21", "2021-04-01", "F01", "regular"),
    ]
    payment = create_payment("2026-01-15", 260.00, "Thomas Huber", "Mitgliederbeitrag Familie Huber 2026")
    result = matching.match_payment_to_member(payment, members)
    assert set(result) == {"M001", "M002", "M003", "M004"}, f"Expected all F01 members, got {result}"


def test_match_family_steiner():
    """Payment with 'Familie Steiner' matches F02 members."""
    members = [
        create_member("M009", "Laura Steiner", "2009-02-14", "2024-03-01", "F02", "regular"),
        create_member("M010", "Patrick Steiner", "1976-10-19", "2024-03-01", "F02", "regular"),
    ]
    payment = create_payment("2026-02-14", 180.00, "P. Steiner", "Familie Steiner")
    result = matching.match_payment_to_member(payment, members)
    assert set(result) == {"M009", "M010"}, f"Expected F02 members, got {result}"


def test_match_by_sender_exact():
    """Exact sender name match."""
    members = [create_member("M005", "Marco Bianchi", "1990-01-17", "2019-08-20", None, "regular")]
    payment = create_payment("2026-01-20", 120.00, "Marco Bianchi", "Beitrag 2026")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M005"], f"Expected ['M005'], got {result}"


def test_match_by_initials():
    """Initials + last name match (S. Meier -> Sandra Meier)."""
    members = [create_member("M006", "Sandra Meier", "1957-09-02", "2003-01-01", None, "pensioner")]
    payment = create_payment("2026-02-03", 80.00, "S. Meier", "Jahresbeitrag")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M006"], f"Expected ['M006'], got {result}"


def test_match_with_title():
    """Sender with title (Hr. Weber -> Urs Weber)."""
    members = [create_member("M015", "Urs Weber", "1955-04-30", "1990-03-01", None, "pensioner")]
    payment = create_payment("2026-04-02", 80.00, "Hr. Weber", "Beitrag Urs")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M015"], f"Expected ['M015'], got {result}"


def test_match_misspelled_name():
    """Misspelled name (Claudia Mueller -> Claudia Muller)."""
    members = [create_member("M012", "Claudia Müller", "1988-10-03", "2017-01-10", None, "regular")]
    payment = create_payment("2026-03-01", 120.00, "Claudia Mueller", "Mitgliederbeitrag")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M012"], f"Expected ['M012'], got {result}"


def test_match_last_name_only():
    """Last name only match (Zimmermann -> all Zimmermann family members)."""
    members = [
        create_member("M020", "Peter Zimmermann", "1972-01-08", "2011-04-01", "F03", "regular"),
        create_member("M021", "Sabine Zimmermann", "1974-09-25", "2011-04-01", "F03", "regular"),
        create_member("M022", "Tim Zimmermann", "2006-08-01", "2014-04-01", "F03", "student"),
    ]
    payment = create_payment("2026-10-02", 100.00, "Zimmermann", "Familie Zimmermann Teilzahlung")
    result = matching.match_payment_to_member(payment, members)
    assert set(result) == {"M020", "M021", "M022"}, f"Expected all F03 members, got {result}"


def test_match_sender_reverse_order():
    """Sender name in reverse order (Baumann Kevin -> Kevin Baumann)."""
    members = [create_member("M019", "Kevin Baumann", "2010-03-03", "2026-06-30", None, "regular")]
    payment = create_payment("2026-06-12", 60.00, "Baumann Kevin", "Beitrag")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M019"], f"Expected ['M019'], got {result}"


def test_match_unmatched_payment():
    """Unrecognized sender should return empty list."""
    members = [create_member("M005", "Marco Bianchi", "1990-01-17", "2019-08-20", None, "regular")]
    payment = create_payment("2026-04-18", 50.00, "R. Kunz", "Spende Grillfest")
    result = matching.match_payment_to_member(payment, members)
    assert result == [], f"Expected [], got {result}"


def test_match_abbreviation():
    """N. Lehmann -> Nadine Lehmann."""
    members = [create_member("M024", "Nadine Lehmann", "1991-11-11", "2018-09-01", None, "regular")]
    payment = create_payment("2026-05-07", 120.00, "N. Lehmann", "Mitgliedschaft")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M024"], f"Expected ['M024'], got {result}"


def test_match_p_steiner():
    """P. Steiner -> Patrick Steiner."""
    members = [
        create_member("M009", "Laura Steiner", "2009-02-14", "2024-03-01", "F02", "regular"),
        create_member("M010", "Patrick Steiner", "1976-10-19", "2024-03-01", "F02", "regular"),
    ]
    payment = create_payment("2026-02-14", 180.00, "P. Steiner", "Familie Steiner")
    result = matching.match_payment_to_member(payment, members)
    assert set(result) == {"M009", "M010"}, f"Expected F02 family members, got {result}"


def test_match_fabienne_schmid():
    """M014 reference match takes priority over sender name match."""
    members = [create_member("M014", "Fabienne Schmid", "2001-08-08", "2023-02-01", None, "student")]
    payment = create_payment("2026-03-22", 60.00, "Fabienne Schmidt", "M014 Beitrag")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M014"], f"Expected ['M014'], got {result}"


def test_match_beat_frei():
    """Beat Frei matches directly."""
    members = [create_member("M011", "Beat Frei", "1979-06-06", "2026-08-15", None, "regular")]
    payment = create_payment("2026-09-01", 60.00, "Beat Frei", "Beitrag 2026")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M011"], f"Expected ['M011'], got {result}"


def test_match_sabine_zimmermann():
    """Sabine Zimmermann matches directly."""
    members = [
        create_member("M020", "Peter Zimmermann", "1972-01-08", "2011-04-01", "F03", "regular"),
        create_member("M021", "Sabine Zimmermann", "1974-09-25", "2011-04-01", "F03", "regular"),
        create_member("M022", "Tim Zimmermann", "2006-08-01", "2014-04-01", "F03", "student"),
    ]
    payment = create_payment("2026-11-03", 100.00, "Sabine Zimmermann", "Rest Familie")
    result = matching.match_payment_to_member(payment, members)
    assert result == ["M021"], f"Expected ['M021'], got {result}"


if __name__ == "__main__":
    test_match_by_member_id_in_reference()
    print("PASS: test_match_by_member_id_in_reference")
    test_match_by_family_name_in_reference()
    print("PASS: test_match_by_family_name_in_reference")
    test_match_family_steiner()
    print("PASS: test_match_family_steiner")
    test_match_by_sender_exact()
    print("PASS: test_match_by_sender_exact")
    test_match_by_initials()
    print("PASS: test_match_by_initials")
    test_match_with_title()
    print("PASS: test_match_with_title")
    test_match_misspelled_name()
    print("PASS: test_match_misspelled_name")
    test_match_last_name_only()
    print("PASS: test_match_last_name_only")
    test_match_sender_reverse_order()
    print("PASS: test_match_sender_reverse_order")
    test_match_unmatched_payment()
    print("PASS: test_match_unmatched_payment")
    test_match_abbreviation()
    print("PASS: test_match_abbreviation")
    test_match_p_steiner()
    print("PASS: test_match_p_steiner")
    test_match_fabienne_schmid()
    print("PASS: test_match_fabienne_schmid")
    test_match_beat_frei()
    print("PASS: test_match_beat_frei")
    test_match_sabine_zimmermann()
    print("PASS: test_match_sabine_zimmermann")
    print("\nAll matching tests passed!")
