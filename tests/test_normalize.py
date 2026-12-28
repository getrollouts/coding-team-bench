"""Tests for R-11: Name normalization."""
import sys
sys.path.insert(0, '..')
from run import normalize

def test_normalize_basic():
    assert normalize("Müller") == "muller"

def test_normalize_umlaut_ae():
    assert normalize("Müller") == "muller"

def test_normalize_umlaut_oe():
    assert normalize("Schöne") == "schone"

def test_normalize_umlaut_ue():
    assert normalize("Müller") == "muller"

def test_normalize_esszett():
    assert normalize("Straße") == "strasse"

def test_normalize_case():
    assert normalize("HELLO") == "hello"

def test_normalize_mixed():
    assert normalize("Müller-Straße") == "muller strasse"

def test_normalize_empty():
    assert normalize("") == ""

def test_normalize_special_chars():
    assert normalize("John@Doe!") == "john doe"

if __name__ == "__main__":
    test_normalize_basic()
    test_normalize_umlaut_ae()
    test_normalize_umlaut_oe()
    test_normalize_umlaut_ue()
    test_normalize_esszett()
    test_normalize_case()
    test_normalize_mixed()
    test_normalize_empty()
    test_normalize_special_chars()
    print("All normalize tests passed!")
