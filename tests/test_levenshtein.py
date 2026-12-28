# Tests for Levenshtein distance
from processor import levenshtein


def test_levenshtein_same():
    """Levenshtein distance of identical strings is 0"""
    assert levenshtein("hans", "hans") == 0


def test_levenshtein_empty():
    """Distance to empty string is length"""
    assert levenshtein("", "hans") == 4
    assert levenshtein("hans", "") == 4


def test_levenshtein_small():
    """Small Levenshtein distances"""
    assert levenshtein("hans", "hansj") == 1
    assert levenshtein("hans", "hans") == 0


def test_levenshtein_medium():
    """Medium Levenshtein distance"""
    assert levenshtein("hans", "hans Mueller") > 2
