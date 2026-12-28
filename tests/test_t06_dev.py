"""Development tests for fee computation (T06)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from tests.fixtures.members import MEMBERS
from tests.fixtures.config import CONFIG
from tests.fixtures.discounts import DISCOUNTS
from tests.fixtures.expected_fees import EXPECTED_FEES_SIMPLE
from clubadmin.fees import compute_fees


def test_compute_fees_basic():
    """Test basic fee computation with simple fixture."""
    fees = compute_fees(MEMBERS, CONFIG, DISCOUNTS)
    
    # Check that we got some results
    assert len(fees) > 0, "No fee records returned"
    
    # Check that all required keys are present
    required_keys = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee']
    for fee in fees:
        for key in required_keys:
            assert key in fee, f"Missing key {key} in fee record"


def test_compute_fees_m0001():
    """Test M0001: adult, regular, member for full year, 10% discount."""
    fees = compute_fees(MEMBERS, CONFIG, DISCOUNTS)
    m0001 = [f for f in fees if f['member_id'] == 'M0001'][0]
    
    # M0001: born 1990-05-15, status=regular, family_id=F001
    # On 2026-01-01: age=35, status=regular -> adult
    # On 2026-07-01: age=36, status=regular -> adult
    # H1 fee: 120/2 = 60, H2 fee: 120/2 = 60
    # Total: 120, discount 10%: 12, final: 108
    assert m0001['class_h1'] == 'adult', f"Expected adult, got {m0001['class_h1']}"
    assert m0001['class_h2'] == 'adult', f"Expected adult, got {m0001['class_h2']}"
    assert m0001['fee_h1'] == '60.00', f"Expected 60.00, got {m0001['fee_h1']}"
    assert m0001['fee_h2'] == '60.00', f"Expected 60.00, got {m0001['fee_h2']}"
    assert m0001['discount'] == '12.00', f"Expected 12.00, got {m0001['discount']}"
    assert m0001['family_reduction'] == '0.00', f"Expected 0.00, got {m0001['family_reduction']}"
    assert m0001['fee'] == '108.00', f"Expected 108.00, got {m0001['fee']}"


def test_compute_fees_m0002_student():
    """Test M0002: student, regular, born 1992-08-20."""
    fees = compute_fees(MEMBERS, CONFIG, DISCOUNTS)
    m0002 = [f for f in fees if f['member_id'] == 'M0002'][0]
    
    # M0002: born 1992-08-20, status=student
    # On 2026-01-01: age=33, status=student -> student
    # On 2026-07-01: age=33, status=student -> student
    assert m0002['class_h1'] == 'student', f"Expected student, got {m0002['class_h1']}"
    assert m0002['class_h2'] == 'student', f"Expected student, got {m0002['class_h2']}"


def test_compute_fees_m0003_youth():
    """Test M0003: youth (born 2010-03-10, status=regular)."""
    fees = compute_fees(MEMBERS, CONFIG, DISCOUNTS)
    m0003 = [f for f in fees if f['member_id'] == 'M0003'][0]
    
    # M0003: born 2010-03-10, status=regular
    # On 2026-01-01: age=15 (turns 16 on 2026-03-10) -> youth
    # On 2026-07-01: age=16 (turns 17 on 2027-03-10) -> youth
    assert m0003['class_h1'] == 'youth', f"Expected youth, got {m0003['class_h1']}"
    assert m0003['class_h2'] == 'youth', f"Expected youth, got {m0003['class_h2']}"


def test_compute_fees_m0004_youth():
    """Test M0004: youth (born 2010-03-10, status=regular)."""
    fees = compute_fees(MEMBERS, CONFIG, DISCOUNTS)
    m0004 = [f for f in fees if f['member_id'] == 'M0004'][0]
    
    # M0004: born 2010-03-10, status=regular
    # Same as M0003 - youth in both halves
    assert m0004['class_h1'] == 'youth', f"Expected youth, got {m0004['class_h1']}"
    assert m0004['class_h2'] == 'youth', f"Expected youth, got {m0004['class_h2']}"


def test_compute_fees_m0005_honorary():
    """Test M0005: honorary member."""
    fees = compute_fees(MEMBERS, CONFIG, DISCOUNTS)
    m0005 = [f for f in fees if f['member_id'] == 'M0005'][0]
    
    # M0005: status=honorary
    # honorary > youth > student > pensioner > adult
    # So honorary is the highest priority
    assert m0005['class_h1'] == 'honorary', f"Expected honorary, got {m0005['class_h1']}"
    assert m0005['class_h2'] == 'honorary', f"Expected honorary, got {m0005['class_h2']}"
    assert m0005['fee_h1'] == '0.00', f"Expected 0.00, got {m0005['fee_h1']}"
    assert m0005['fee_h2'] == '0.00', f"Expected 0.00, got {m0005['fee_h2']}"


def test_compute_fees_m0006_only_h1():
    """Test M0006: pensioner, only member in H1 (left 2026-06-30)."""
    fees = compute_fees(MEMBERS, CONFIG, DISCOUNTS)
    m0006 = [f for f in fees if f['member_id'] == 'M0006'][0]
    
    # M0006: born 1960-06-15, status=regular, left=2026-06-30
    # On 2026-01-01: age=65 (turns 66 on 2026-06-15) -> pensioner (>= 65)
    # H1: member (joined 2015-03-01, left 2026-06-30)
    # H2: not a member (left 2026-06-30, before 2026-07-01)
    assert m0006['class_h1'] == 'pensioner', f"Expected pensioner, got {m0006['class_h1']}"
    assert m0006['class_h2'] == '', f"Expected empty, got {m0006['class_h2']}"
    assert m0006['fee_h1'] == '40.00', f"Expected 40.00, got {m0006['fee_h1']}"
    assert m0006['fee_h2'] == '0.00', f"Expected 0.00, got {m0006['fee_h2']}"


def test_compute_fees_empty_members():
    """Test with empty members list."""
    fees = compute_fees([], CONFIG, [])
    assert len(fees) == 0, "Expected empty list for empty members"


def test_compute_fees_no_discounts():
    """Test with no discounts."""
    fees = compute_fees(MEMBERS, CONFIG, [])
    
    # M0001 has 10% discount in DISCOUNTS, but not in []
    m0001 = [f for f in fees if f['member_id'] == 'M0001'][0]
    assert m0001['discount'] == '0.00', f"Expected 0.00, got {m0001['discount']}"
    assert m0001['fee'] == '120.00', f"Expected 120.00, got {m0001['fee']}"


def test_compute_fees_sorted_by_member_id():
    """Test that fees are sorted by member_id."""
    fees = compute_fees(MEMBERS, CONFIG, DISCOUNTS)
    member_ids = [f['member_id'] for f in fees]
    assert member_ids == sorted(member_ids), "Fees should be sorted by member_id"
