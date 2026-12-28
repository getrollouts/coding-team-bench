"""Tests for R-01: Rounding."""
import math
import sys
sys.path.insert(0, '..')
from run import round2, fmt

def test_round2_zero():
    assert round2(0) == 0.00

def test_round2_positive():
    assert round2(1.235) == 1.24

def test_round2_negative():
    assert round2(-1.235) == -1.24

def test_round2_half_up():
    assert round2(2.555) == 2.56
    assert round2(2.545) == 2.55

def test_round2_none():
    assert round2(None) == 0.00

def test_round2_integer():
    assert round2(100) == 100.00

def test_fmt_format():
    assert fmt(120) == "120.00"
    assert fmt(60.5) == "60.50"
    assert fmt(0) == "0.00"

if __name__ == "__main__":
    test_round2_zero()
    test_round2_positive()
    test_round2_negative()
    test_round2_half_up()
    test_round2_none()
    test_round2_integer()
    test_fmt_format()
    print("All rounding tests passed!")
