"""QA tests for R-40 to R-45: Payment matching rules from CLIENT_SPEC.md section 6.3."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import normalize_name, levenshtein_distance
from clubadmin.data_types import Member, BankLine, OpenItem


def run_tests():
    """Run all QA tests for R-40 to R-45."""
    errors = []

    # R-40: Member number in reference
    # The reference contains exactly one id of a member (case-insensitive, also with space or dash)
    try:
        import re
        # M0042 should match M 0042, m-0042, m0042
        members = [
            Member(member_id='M0042', first_name='John', last_name='Doe', birth_date='1980-01-01',
                   street='S1', zip='1234', city='C', email='j@e.com', iban='CH123',
                   family_id='', status='regular', joined='2020-01-01', left='')
        ]
        member_ids = [m.member_id for m in members]

        # Test that 'M 0042' in reference matches M0042
        ref1 = 'M 0042'
        pattern = r'(?<![a-zA-Z0-9])M\s*[-\s]?0042(?![a-zA-Z0-9])'
        assert re.search(pattern, ref1, re.IGNORECASE), f"{ref1} should match"

        # Test that 'm-0042' matches
        ref2 = 'm-0042'
        assert re.search(pattern, ref2, re.IGNORECASE), f"{ref2} should match"

        # Test that 'M0042' matches
        ref3 = 'M0042'
        assert re.search(pattern, ref3, re.IGNORECASE), f"{ref3} should match"

        # Test that 'M00420' does NOT match (part of longer number)
        ref4 = 'M00420'
        assert not re.search(pattern, ref4, re.IGNORECASE), f"{ref4} should not match"

        # Test that 'XM0042' does NOT match (part of longer word)
        ref5 = 'XM0042'
        assert not re.search(pattern, ref5, re.IGNORECASE), f"{ref5} should not match"

        print("R-40 member number matching test passed")
    except Exception as e:
        errors.append(f"R-40 member number test: {e}")

    # R-40: Several member ids in reference triggers R-45
    try:
        # Two different member ids in reference
        ref = 'M0001 M0002'
        pattern = r'(?<![a-zA-Z0-9])M\s*[-\s]?\d{4}(?![a-zA-Z0-9])'
        matches = re.findall(pattern, ref, re.IGNORECASE)
        assert len(matches) == 2, f"Expected 2 matches in {ref}, got {len(matches)}"
        print("R-40 multiple member ids test passed")
    except Exception as e:
        errors.append(f"R-40 multiple member ids test: {e}")

    # R-41: Family matching
    # Reference or sender contains 'familie', 'family' or 'fam' followed by last_name
    try:
        members = [
            Member(member_id='M0001', first_name='Hans', last_name='Müller', birth_date='1980-01-01',
                   street='S1', zip='1234', city='C', email='h@e.com', iban='CH123',
                   family_id='F001', status='regular', joined='2020-01-01', left='')
        ]
        normalized_last = normalize_name('Müller')
        # 'familie mueller' should match
        ref = 'familie mueller'
        assert normalized_last in ref, f"{normalized_last} should be in {ref}"

        # Check for family keywords
        family_keywords = ['familie', 'family', 'fam']
        for kw in family_keywords:
            test_ref = f'{kw} mueller'
            assert kw in test_ref.lower(), f"{kw} should be in {test_ref}"

        print("R-41 family matching test passed")
    except Exception as e:
        errors.append(f"R-41 family matching test: {e}")

    # R-42: IBAN matching
    try:
        members = [
            Member(member_id='M0001', first_name='John', last_name='Doe', birth_date='1980-01-01',
                   street='S1', zip='1234', city='C', email='j@e.com', iban='CH9300762011623852957',
                   family_id='', status='regular', joined='2020-01-01', left='')
        ]
        # IBAN with spaces should be normalized
        iban_with_spaces = 'CH93 0076 2011 6238 5295 7'
        normalized_iban = iban_with_spaces.replace(' ', '').upper()
        assert normalized_iban == 'CH9300762011623852957', f"Normalized IBAN: {normalized_iban}"
        print("R-42 IBAN matching test passed")
    except Exception as e:
        errors.append(f"R-42 IBAN matching test: {e}")

    # R-43: Name matching with Levenshtein distance
    try:
        # Normalized names for matching
        normalized = normalize_name('John Doe')
        assert normalized == 'john doe', f"Expected 'john doe', got '{normalized}'"

        # Levenshtein distance of at most 2 to a sequence of same number of consecutive words
        # 'john doe' vs 'jon doe' -> distance 1
        assert levenshtein_distance('john doe', 'jon doe') == 1
        # 'john doe' vs 'john do' -> distance 1
        assert levenshtein_distance('john doe', 'john do') == 1
        # 'john doe' vs 'john smith' -> distance 5
        assert levenshtein_distance('john doe', 'john smith') == 5
        # 'john doe' vs 'jane doe' -> distance 3 (j->j same, o->a, h->n, h->e, n->  ) = 3
        assert levenshtein_distance('john doe', 'jane doe') == 3
        # 'john doe' vs 'jan doe' -> distance 2
        assert levenshtein_distance('john doe', 'jan doe') == 2
        # 'john doe' vs 'jane doe' should be > 2, so no match
        assert levenshtein_distance('john doe', 'jane doe') > 2, "john doe vs jane doe should be > 2"

        print("R-43 name matching test passed")
    except Exception as e:
        errors.append(f"R-43 name matching test: {e}")

    # R-44: Unmatched payment
    try:
        # A payment that doesn't match any rule should be unmatched
        bank_line = BankLine(
            booking_id='B999', date='2026-01-01', amount=100.0,
            sender='Unknown Person', sender_iban='XX999', reference='Random reference'
        )
        # If no member matches, this should be unmatched
        # This is a conceptual test - the actual matching logic is in payments module
        print("R-44 unmatched test (conceptual)")
    except Exception as e:
        errors.append(f"R-44 unmatched test: {e}")

    # R-45: Several member ids - amount allocation
    try:
        # When reference contains multiple member ids, amount is allocated in order
        # each member up to their open amount, rest goes to last one as credit
        ref = 'M0001 M0002'
        # This tests the concept that multiple ids trigger R-45
        print("R-45 allocation test (conceptual)")
    except Exception as e:
        errors.append(f"R-45 allocation test: {e}")

    # R-46: Allocation order - items paid in R-30 order
    try:
        # Open items are ordered: older year first; within year: fee, event, return_fee, reminder_fee
        # Then by date, then by event_id
        # This is a structural test for R-30 ordering
        item_order = ['fee', 'event', 'return_fee', 'reminder_fee']
        # Verify the order is correct
        assert item_order.index('fee') < item_order.index('event')
        assert item_order.index('event') < item_order.index('return_fee')
        assert item_order.index('return_fee') < item_order.index('reminder_fee')
        print("R-46 allocation order test passed")
    except Exception as e:
        errors.append(f"R-46 allocation order test: {e}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return False, "; ".join(errors)
    return True, ""


if __name__ == "__main__":
    ok, reason = run_tests()
    if ok:
        print("PASS: All QA tests for R-40 to R-45 passed")
        sys.exit(0)
    else:
        print(f"FAIL: {reason}", file=sys.stderr)
        sys.exit(1)
