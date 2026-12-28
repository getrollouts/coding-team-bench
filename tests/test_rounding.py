# Rounding tests
import math

def test_round_half_up():
    """R-01: 0.005 rounds to 0.01"""
    import main
    assert main.round2(0.005) == 0.01
    assert main.round2(0.015) == 0.02
    assert main.round2(0.025) == 0.03
    assert main.round2(0.035) == 0.04
    assert main.round2(0.045) == 0.05
    assert main.round2(0.055) == 0.06
    assert main.round2(1.005) == 1.01
    assert main.round2(120 / 2) == 60.0
    assert main.round2(60 / 2) == 30.0
