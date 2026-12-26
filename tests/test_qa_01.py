"""QA Test 01: R-01 Rounding - half-up rounding at computation time.

R-01 states: Every amount that is computed is rounded to 2 decimals, half up
(0.005 becomes 0.01), at the moment it is computed, not only at the end.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.rounding import round_half_up


def test_round_half_up_0005():
    """0.005 should round to 0.01 (half up)."""
    assert round_half_up(0.005, 2) == 0.01


def test_round_half_up_0015():
    """0.015 should round to 0.02 (half up)."""
    assert round_half_up(0.015, 2) == 0.02


def test_round_half_up_0025():
    """0.025 should round to 0.03 (half up)."""
    assert round_half_up(0.025, 2) == 0.03


def test_round_half_up_negative():
    """Negative values should also round half up (away from zero)."""
    assert round_half_up(-0.005, 2) == -0.01


def test_round_half_up_exact_values():
    """Values already at 2 decimals should stay the same."""
    assert round_half_up(1.50, 2) == 1.50
    assert round_half_up(0.00, 2) == 0.00
    assert round_half_up(120.00, 2) == 120.00


def test_round_half_up_more_decimals():
    """Values with more than 2 decimals should round properly."""
    assert round_half_up(1.234, 2) == 1.23
    assert round_half_up(1.236, 2) == 1.24
    assert round_half_up(1.235, 2) == 1.24


def test_round_half_up_many_decimals():
    """Values with many decimals should round correctly."""
    assert round_half_up(1.00005, 2) == 1.00
    assert round_half_up(1.0005, 2) == 1.00
    assert round_half_up(1.005, 2) == 1.01


if __name__ == '__main__':
    import traceback
    tests = [
        test_round_half_up_0005,
        test_round_half_up_0015,
        test_round_half_up_0025,
        test_round_half_up_negative,
        test_round_half_up_exact_values,
        test_round_half_up_more_decimals,
        test_round_half_up_many_decimals,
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
