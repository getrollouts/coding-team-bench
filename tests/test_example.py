"""Test the program against the example files and verify expected behavior."""

import csv
import os
import sys
from datetime import date

# Add the repo root to path
sys.path.insert(0, '/work/repo')

from kasse.models import Member, Family, Payment, MatchedPayment, MemberBalance
from kasse.storage import read_members, read_payments, write_owed_csv
from kasse.fees import calculate_member_fee, calculate_family_fee, compute_all_balances
from kasse.matching import match_payments, apply_payments_to_balances, _normalize
from kasse.reminders import identify_reminder_candidates, send_reminders
from kasse.report import generate_summary


def test_read_members():
    """Test that members are read correctly from the CSV."""
    members = read_members("examples/members.csv")
    assert len(members) == 24, f"Expected 24 members, got {len(members)}"
    
    # Check first member
    m001 = next(m for m in members if m.member_id == "M001")
    assert m001.name == "Anna Huber"
    assert m001.birth_date == date(1984, 3, 12)
    assert m001.family_id == "F01"
    assert m001.status == "regular"
    
    # Check honorary member
    m008 = next(m for m in members if m.member_id == "M008")
    assert m008.status == "honorary"
    
    # Check student
    m007 = next(m for m in members if m.member_id == "M007")
    assert m007.status == "student"
    
    # Check pensioner
    m006 = next(m for m in members if m.member_id == "M006")
    assert m006.status == "pensioner"
    
    print("test_read_members: PASSED")


def test_read_payments():
    """Test that payments are read correctly from the CSV."""
    payments = read_payments("examples/bank.csv")
    assert len(payments) == 15, f"Expected 15 payments, got {len(payments)}"
    
    # Check first payment
    p0 = payments[0]
    assert p0.date == date(2026, 1, 15)
    assert p0.amount == 260.0
    assert p0.sender == "Thomas Huber"
    assert "Familie Huber" in p0.reference
    
    # Check an unmatched payment
    p4 = payments[4]  # index 4 is the 5th payment (R. Kunz, Spende)
    assert "Spende" in p4.reference
    
    print("test_read_payments: PASSED")


def test_fee_regular_adult():
    """Test fee calculation for regular adult."""
    member = Member(
        member_id="M001",
        name="Anna Huber",
        birth_date=date(1984, 3, 12),
        address="Dorfstrasse 4, 5079 Zeihen",
        email="anna.huber@example.ch",
        joined=date(2015, 2, 1),
        family_id="F01",
        status="regular"
    )
    # 2026: age = 2026-1984 = 42 (adult), joined before June 30 -> full price
    fee = calculate_member_fee(member, 2026)
    assert fee == 120.0, f"Expected 120.0, got {fee}"
    print("test_fee_regular_adult: PASSED")


def test_fee_regular_child():
    """Test fee calculation for regular child under 18."""
    member = Member(
        member_id="M003",
        name="Lea Huber",
        birth_date=date(2012, 5, 9),
        address="Dorfstrasse 4, 5079 Zeihen",
        email="",
        joined=date(2018, 3, 15),
        family_id="F01",
        status="regular"
    )
    # 2026: age = 2026-2012 = 14 (child), joined before June 30 -> 60
    fee = calculate_member_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0, got {fee}"
    print("test_fee_regular_child: PASSED")


def test_fee_student():
    """Test fee calculation for student."""
    member = Member(
        member_id="M007",
        name="Jonas Keller",
        birth_date=date(2003, 4, 25),
        address="Schulweg 7, 5072 Oeschgen",
        email="jonas.k@example.ch",
        joined=date(2022, 9, 1),
        family_id=None,
        status="student"
    )
    # 2026: student -> 80, but joined after June 30 -> half price = 40
    fee = calculate_member_fee(member, 2026)
    assert fee == 40.0, f"Expected 40.0, got {fee}"
    print("test_fee_student: PASSED")


def test_fee_pensioner():
    """Test fee calculation for pensioner."""
    member = Member(
        member_id="M006",
        name="Sandra Meier",
        birth_date=date(1957, 9, 2),
        address="Hauptstrasse 33, 5070 Frick",
        email="",
        joined=date(2003, 1, 1),
        family_id=None,
        status="pensioner"
    )
    # 2026: pensioner -> 80, joined before June 30 -> full price
    fee = calculate_member_fee(member, 2026)
    assert fee == 80.0, f"Expected 80.0, got {fee}"
    print("test_fee_pensioner: PASSED")


def test_fee_honorary():
    """Test fee calculation for honorary member."""
    member = Member(
        member_id="M008",
        name="Ruth Brunner",
        birth_date=date(1948, 12, 11),
        address="Lindenweg 2, 5070 Frick",
        email="",
        joined=date(1975, 5, 1),
        family_id=None,
        status="honorary"
    )
    fee = calculate_member_fee(member, 2026)
    assert fee == 0.0, f"Expected 0.0, got {fee}"
    print("test_fee_honorary: PASSED")


def test_fee_half_price_adult():
    """Test half price for regular adult joining after June 30."""
    member = Member(
        member_id="M011",
        name="Beat Frei",
        birth_date=date(1979, 6, 6),
        address="Mühleweg 15, 5074 Eiken",
        email="beat.frei@example.ch",
        joined=date(2026, 8, 15),
        family_id=None,
        status="regular"
    )
    # 2026: adult -> 120, joined Aug 15 > June 30 -> half = 60
    fee = calculate_member_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0, got {fee}"
    print("test_fee_half_price_adult: PASSED")


def test_fee_half_price_child():
    """Test half price for regular child joining after June 30."""
    member = Member(
        member_id="M019",
        name="Kevin Baumann",
        birth_date=date(2010, 3, 3),
        address="Wiesenweg 11, 5074 Eiken",
        email="",
        joined=date(2026, 6, 30),
        family_id=None,
        status="regular"
    )
    # 2026: child (16) -> 60, joined June 30 = June 30, NOT after -> full 60
    # Note: June 30 is NOT after June 30, so full price
    fee = calculate_member_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0, got {fee}"
    print("test_fee_half_price_child: PASSED")


def test_fee_half_price_child_joined_august():
    """Test half price for regular child joining after June 30."""
    member = Member(
        member_id="M017",
        name="Daniel Graf",
        birth_date=date(1985, 5, 16),
        address="Gartenstrasse 6, 5072 Oeschgen",
        email="daniel.graf@example.ch",
        joined=date(2026, 7, 1),
        family_id=None,
        status="regular"
    )
    # 2026: adult -> 120, joined July 1 > June 30 -> half = 60
    fee = calculate_member_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0, got {fee}"
    print("test_fee_half_price_child_joined_august: PASSED")


def test_family_fee():
    """Test family fee calculation with cap."""
    family_members = [
        Member("M001", "Anna Huber", date(1984, 3, 12), "Dorfstrasse 4, 5079 Zeihen", "anna.huber@example.ch", date(2015, 2, 1), "F01", "regular"),
        Member("M002", "Thomas Huber", date(1982, 7, 30), "Dorfstrasse 4, 5079 Zeihen", "t.huber@example.ch", date(2015, 2, 1), "F01", "regular"),
        Member("M003", "Lea Huber", date(2012, 5, 9), "Dorfstrasse 4, 5079 Zeihen", "", date(2018, 3, 15), "F01", "regular"),
        Member("M004", "Nico Huber", date(2015, 11, 21), "Dorfstrasse 4, 5079 Zeihen", "", date(2021, 4, 1), "F01", "regular"),
    ]
    family = Family("F01", family_members)
    
    # Individual fees: 120 + 120 + 60 + 60 = 360, capped at 260
    fee = calculate_family_fee(family, 2026)
    assert fee == 260.0, f"Expected 260.0, got {fee}"
    print("test_family_fee: PASSED")


def test_family_fee_no_cap():
    """Test family fee without cap (small family)."""
    family_members = [
        Member("M009", "Laura Steiner", date(2009, 2, 14), "Rebbergstrasse 9, 5073 Gipf-Oberfrick", "", date(2024, 3, 1), "F02", "regular"),
        Member("M010", "Patrick Steiner", date(1976, 10, 19), "Rebbergstrasse 9, 5073 Gipf-Oberfrick", "p.steiner@example.ch", date(2024, 3, 1), "F02", "regular"),
    ]
    family = Family("F02", family_members)
    
    # Laura: age 17, child -> 60
    # Patrick: age 50, adult -> 120
    # Total: 180, no cap needed
    fee = calculate_family_fee(family, 2026)
    assert fee == 180.0, f"Expected 180.0, got {fee}"
    print("test_family_fee_no_cap: PASSED")


def test_compute_all_balances():
    """Test that all balances are computed correctly."""
    members = read_members("examples/members.csv")
    balances = compute_all_balances(members, 2026)
    
    assert len(balances) == 24, f"Expected 24 balances, got {len(balances)}"
    
    # M008 is honorary -> 0
    assert balances["M008"].total_fee == 0.0, f"M008 should be 0, got {balances['M008'].total_fee}"
    
    # M001 (Anna Huber, regular adult in F01) - should be proportional
    # F01 total individual: 120+120+60+60 = 360, capped at 260
    # Anna: 120/360 * 260 = 86.67
    assert balances["M001"].total_fee > 0, f"M001 should have a fee"
    
    print("test_compute_all_balances: PASSED")


def test_match_by_member_id():
    """Test matching payments by member ID in reference."""
    members = read_members("examples/members.csv")
    payments = read_payments("examples/bank.csv")
    
    matched, unmatched = match_payments(members, payments)
    
    # M005 payment has reference "Beitrag 2026 M005"
    m005_payment = next(p for p in payments if "M005" in p.reference)
    matched_m005 = next(m for m in matched if m.payment == m005_payment)
    assert matched_m005.member is not None
    assert matched_m005.member.member_id == "M005"
    
    print("test_match_by_member_id: PASSED")


def test_match_by_family_name():
    """Test matching payments by family name in reference."""
    members = read_members("examples/members.csv")
    payments = read_payments("examples/bank.csv")
    
    matched, unmatched = match_payments(members, payments)
    
    # Thomas Huber pays "Mitgliederbeitrag Familie Huber 2026"
    huber_family_payment = next(p for p in payments if "Familie Huber" in p.reference)
    matched_huber = next(m for m in matched if m.payment == huber_family_payment)
    assert matched_huber.family is not None
    assert matched_huber.family.family_id == "F01"
    
    print("test_match_by_family_name: PASSED")


def test_match_by_sender_name():
    """Test matching payments by sender name with fuzzy matching."""
    members = read_members("examples/members.csv")
    payments = read_payments("examples/bank.csv")
    
    matched, unmatched = match_payments(members, payments)
    
    # S. Meier should match Sandra Meier
    meier_payment = next(p for p in payments if p.sender == "S. Meier")
    matched_meier = next(m for m in matched if m.payment == meier_payment)
    assert matched_meier.member is not None
    assert matched_meier.member.member_id == "M006"
    
    print("test_match_by_sender_name: PASSED")


def test_unmatched_payments():
    """Test that unmatched payments are correctly identified."""
    members = read_members("examples/members.csv")
    payments = read_payments("examples/bank.csv")
    
    matched, unmatched = match_payments(members, payments)
    
    # R. Kunz "Spende Grillfest" should be unmatched
    kunz_payment = next(p for p in payments if p.sender == "R. Kunz")
    assert kunz_payment in unmatched, "R. Kunz payment should be unmatched"
    
    # Sammelkonto "Kuchenstand Dorffest" should be unmatched
    sammel_payment = next(p for p in payments if p.sender == "Sammelkonto Kuchenverkauf")
    assert sammel_payment in unmatched, "Sammelkonto payment should be unmatched"
    
    print(f"test_unmatched_payments: PASSED ({len(unmatched)} unmatched)")


def test_apply_payments():
    """Test that payments are applied correctly to balances."""
    members = read_members("examples/members.csv")
    payments = read_payments("examples/bank.csv")
    
    balances = compute_all_balances(members, 2026)
    matched, unmatched = match_payments(members, payments)
    apply_payments_to_balances(matched, balances)
    
    # M008 (honorary) should have 0 owed and 0 paid
    assert balances["M008"].amount_owed == 0.0
    assert balances["M008"].total_paid == 0.0
    
    # M005 should have paid 120 (full)
    assert balances["M005"].total_paid == 120.0, f"M005 paid {balances['M005'].total_paid}"
    assert balances["M005"].amount_owed == 0.0, f"M005 owed {balances['M005'].amount_owed}"
    
    print("test_apply_payments: PASSED")


def test_reminder_candidates():
    """Test identification of reminder candidates."""
    members = read_members("examples/members.csv")
    balances = compute_all_balances(members, 2026)
    
    reference_date = date(2026, 12, 31)
    candidates = identify_reminder_candidates(balances, reference_date)
    
    # All members who still owe money should be candidates
    owe_count = sum(1 for b in balances.values() if b.amount_owed > 0)
    assert len(candidates) == owe_count, f"Expected {owe_count} candidates, got {len(candidates)}"
    
    # M008 (honorary) should not be a candidate
    m008_balance = balances["M008"]
    assert m008_balance not in candidates, "Honorary member should not be a candidate"
    
    print(f"test_reminder_candidates: PASSED ({len(candidates)} candidates)")


def test_generate_summary():
    """Test summary report generation."""
    members = read_members("examples/members.csv")
    payments = read_payments("examples/bank.csv")
    
    balances = compute_all_balances(members, 2026)
    matched, unmatched = match_payments(members, payments)
    apply_payments_to_balances(matched, balances)
    
    summary = generate_summary(balances, unmatched, date(2026, 12, 31))
    
    assert "JAHRESBERICHT" in summary
    assert "EINKOMMEN NACH KATEGORIE" in summary
    assert "GESAMTEINNAHMEN" in summary
    assert "OFFENE BETRÄGE" in summary
    assert "NICHT ZUGORDNETE ZAHLUNGEN" in summary
    
    print("test_generate_summary: PASSED")


def test_write_owed_csv():
    """Test that owed.csv is written correctly."""
    import tempfile
    import os
    
    members = read_members("examples/members.csv")
    payments = read_payments("examples/bank.csv")
    
    balances = compute_all_balances(members, 2026)
    matched, unmatched = match_payments(members, payments)
    apply_payments_to_balances(matched, balances)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        owed_path = os.path.join(tmpdir, "owed.csv")
        write_owed_csv(owed_path, list(balances.values()))
        
        with open(owed_path, "r") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        # Check header
        assert set(rows[0].keys()) == {"member_id", "amount"}
        
        # Check that honorary members are not in the list
        member_ids = [r["member_id"] for r in rows]
        assert "M008" not in member_ids, "Honorary member M008 should not be in owed.csv"
        assert "M023" not in member_ids, "Honorary member M023 should not be in owed.csv"
        
        # Check that fully paid members are not in the list
        assert "M005" not in member_ids, "Fully paid member M005 should not be in owed.csv"
        
        print(f"test_write_owed_csv: PASSED ({len(rows)} members with balance)")


def test_normalize():
    """Test string normalization for fuzzy matching."""
    # Test that common words are removed
    assert "huber" in _normalize("Familie Huber")
    assert "huber" in _normalize("Familie Huber 2026")
    
    # Test that special chars are removed
    assert "mueller" in _normalize("Claudia Müller")
    
    print("test_normalize: PASSED")


def test_partial_payments():
    """Test that partial payments from the same sender are matched."""
    members = read_members("examples/members.csv")
    payments = read_payments("examples/bank.csv")
    
    matched, unmatched = match_payments(members, payments)
    
    # Jonas Keller pays in two parts: 40 + 40 = 80
    jonas_payments = [p for p in payments if "Jonas Keller" in p.sender or "Beitrag Teil" in p.reference]
    jonas_matched = [m for m in matched if any(p == m.payment for p in jonas_payments)]
    
    assert len(jonas_matched) == 2, f"Expected 2 matched payments for Jonas Keller, got {len(jonas_matched)}"
    
    # Apply to balances
    balances = compute_all_balances(members, 2026)
    apply_payments_to_balances(matched, balances)
    
    # Jonas should have paid 80 (total for student with half price)
    jonas_balance = balances["M007"]
    assert jonas_balance.total_paid == 80.0, f"Jonas paid {jonas_balance.total_paid}"
    assert jonas_balance.amount_owed == 0.0, f"Jonas owed {jonas_balance.amount_owed}"
    
    print("test_partial_payments: PASSED")


def test_family_payment_distribution():
    """Test that family payments are distributed proportionally."""
    members = read_members("examples/members.csv")
    payments = read_payments("examples/bank.csv")
    
    balances = compute_all_balances(members, 2026)
    matched, unmatched = match_payments(members, payments)
    apply_payments_to_balances(matched, balances)
    
    # F01 (Huber family) paid 260 total
    # Individual fees: 120 + 120 + 60 + 60 = 360, capped at 260
    # Anna: 120/360 * 260 = 86.67
    # Thomas: 120/360 * 260 = 86.67
    # Lea: 60/360 * 260 = 43.33
    # Nico: 60/360 * 260 = 43.33
    
    total_paid_f01 = sum(balances[f"M00{i}"].total_paid for i in range(1, 5))
    assert abs(total_paid_f01 - 260.0) < 0.01, f"F01 total paid {total_paid_f01}"
    
    print("test_family_payment_distribution: PASSED")


if __name__ == "__main__":
    tests = [
        test_read_members,
        test_read_payments,
        test_fee_regular_adult,
        test_fee_regular_child,
        test_fee_student,
        test_fee_pensioner,
        test_fee_honorary,
        test_fee_half_price_adult,
        test_fee_half_price_child,
        test_fee_half_price_child_joined_august,
        test_family_fee,
        test_family_fee_no_cap,
        test_compute_all_balances,
        test_match_by_member_id,
        test_match_by_family_name,
        test_match_by_sender_name,
        test_unmatched_payments,
        test_apply_payments,
        test_reminder_candidates,
        test_generate_summary,
        test_write_owed_csv,
        test_normalize,
        test_partial_payments,
        test_family_payment_distribution,
    ]
    
    passed = 0
    failed = 0
    failures = []
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            failures.append((test.__name__, str(e)))
            print(f"{test.__name__}: FAILED - {e}")
    
    print(f"\n{'='*60}")
    print(f"Results: {passed} passed, {failed} failed out of {passed + failed} tests")
    if failures:
        print("\nFailures:")
        for name, error in failures:
            print(f"  {name}: {error}")
    
    if failed > 0:
        sys.exit(1)
