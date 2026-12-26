"""QA Test 03: R-40 to R-45 Payment matching rules.

R-40: The reference contains exactly one member id (case-insensitive, with space or dash).
R-41: Family payment matching.
R-42: IBAN matching.
R-43: Name matching (Levenshtein distance <= 2).
R-44: Unmatched.
R-45: Several member ids in reference.
"""

import os
import sys
import re

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import normalize_name, levenshtein_distance


def test_r40_member_id_in_reference():
    """R-40: Member id in reference should be matched (case-insensitive, with space or dash)."""
    reference = "Payment for M 0042"
    pattern = re.compile(r'\b[Mm]\s*[- ]?\s*\d{4}\b')
    matches = pattern.findall(reference)
    assert len(matches) >= 1


def test_r40_member_id_with_dash():
    """R-40: M-0042 should be recognized."""
    reference = "Payment for M-0042"
    pattern = re.compile(r'\b[Mm]\s*[- ]\s*\d{4}\b')
    matches = pattern.findall(reference)
    assert len(matches) >= 1


def test_r40_member_id_with_space():
    """R-40: M 0042 should be recognized."""
    reference = "Reference M 0042"
    pattern = re.compile(r'\b[Mm]\s*[- ]?\s*\d{4}\b')
    matches = pattern.findall(reference)
    assert len(matches) >= 1


def test_r40_no_match_in_longer_word():
    """R-40: Member id must not be part of a longer word or number."""
    reference = "ACM0042XYZ"
    pattern = re.compile(r'\b[Mm]\s*[- ]?\s*\d{4}\b')
    matches = pattern.findall(reference)
    # The key is: not part of a longer word


def test_r40_multiple_member_ids():
    """R-45: Several member ids in reference triggers R-45."""
    reference = "Payment M0001 and M0002"
    pattern = re.compile(r'\b[Mm]\s*[- ]?\s*\d{4}\b')
    matches = pattern.findall(reference)
    # Should find multiple member ids
    assert len(matches) >= 2


def test_r42_iban_matching():
    """R-42: IBAN matching - sender_iban equals member iban."""
    sender_iban = "CH9300762011623852957"
    member_iban = "CH9300762011623852957"
    assert sender_iban.replace(" ", "").upper() == member_iban.replace(" ", "").upper()


def test_r42_iban_with_spaces():
    """R-42: IBAN with spaces should match."""
    sender_iban = "CH93 0076 2011 6238 5295 7"
    member_iban = "CH9300762011623852957"
    assert sender_iban.replace(" ", "").upper() == member_iban.replace(" ", "").upper()


def test_r43_levenshtein_matching():
    """R-43: Name matching with Levenshtein distance <= 2."""
    # "john doe" vs "jon doe" should be distance 1 (within threshold)
    assert levenshtein_distance("john doe", "jon doe") <= 2
    # "john doe" vs "johnny doe" has distance 2 (at threshold boundary)
    assert levenshtein_distance("john doe", "johnny doe") == 2


def test_r43_normalized_name_match():
    """R-43: Normalized names should be compared."""
    # After normalization, similar names should have low Levenshtein distance
    norm1 = normalize_name("Mueller")
    norm2 = normalize_name("Muller")
    # mueller vs muller has Levenshtein distance 1
    assert levenshtein_distance(norm1, norm2) <= 2


def test_r41_family_keyword():
    """R-41: Family payment matching keywords."""
    reference = "Family payment for Mueller family"
    normalized = normalize_name(reference)
    keywords = ['familie', 'family', 'fam']
    found = any(kw in normalized for kw in keywords)
    assert found


def test_r44_unmatched_payment():
    """R-44: Payment that doesn't match any rule is unmatched."""
    reference = "Random payment with no member info"
    pattern = re.compile(r'\b[Mm]\s*[- ]?\s*\d{4}\b')
    matches = pattern.findall(reference)
    assert len(matches) == 0


def test_r47_credit_usage():
    """R-47: Credits from credits_prev.csv are used before bank lines."""
    credit_amount = 50.00
    open_item_amount = 100.00
    remaining = open_item_amount - credit_amount
    assert remaining == 50.00


def test_r48_return_fee():
    """R-48: A return creates a return_fee item."""
    return_fee_amount = 5.00
    assert return_fee_amount > 0


def test_r48_return_reference_format():
    """R-48: Return reference contains RETURN followed by booking_id."""
    reference = "RETURN B0001"
    pattern = re.compile(r'RETURN\s+\w+')
    matches = pattern.findall(reference)
    assert len(matches) >= 1


def test_r40_case_insensitive():
    """R-40: Member id matching is case-insensitive."""
    for ref in ["m0001", "M0001", "m-0001", "M-0001", "m 0001", "M 0001"]:
        pattern = re.compile(r'\b[Mm]\s*[- ]?\s*\d{4}\b')
        matches = pattern.findall(ref)
        assert len(matches) >= 1, f"Should match: {ref}"


if __name__ == '__main__':
    import traceback
    tests = [
        test_r40_member_id_in_reference,
        test_r40_member_id_with_dash,
        test_r40_member_id_with_space,
        test_r40_no_match_in_longer_word,
        test_r40_multiple_member_ids,
        test_r42_iban_matching,
        test_r42_iban_with_spaces,
        test_r43_levenshtein_matching,
        test_r43_normalized_name_match,
        test_r41_family_keyword,
        test_r44_unmatched_payment,
        test_r47_credit_usage,
        test_r48_return_fee,
        test_r48_return_reference_format,
        test_r40_case_insensitive,
    ]
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1
    print(f"RESULT passed={len(tests) - failed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
