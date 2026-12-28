# Tests for R-01: Rounding (half up)
from processor import round2


def test_round_half_up():
    """R-01: 0.005 becomes 0.01"""
    assert round2(0.005) == 0.01


def test_round_normal():
    """R-01: Normal rounding"""
    assert round2(1.234) == 1.23
    assert round2(1.236) == 1.24


def test_round_half_down():
    """R-01: 0.004 rounds down"""
    assert round2(0.004) == 0.0


def test_round_120():
    """R-01: Full amounts"""
    assert round2(120) == 120.0
    assert round2(60) == 60.0


def test_round_half_fee():
    """R-01: Half fee"""
    assert round2(120 / 2) == 60.0
    assert round2(80 / 2) == 40.0
    assert round2(60 / 2) == 30.0
