# Tests for R-11: Normalized names
from processor import normalize_name


def test_basic_normalization():
    """R-11: Basic normalization"""
    assert normalize_name("Hans") == "hans"


def test_umlauts():
    """R-11: Umlauts converted"""
    assert normalize_name("Björn") == "bjoern"
    assert normalize_name("Schuler") == "schuler"
    assert normalize_name("Müller") == "mueller"


def test_esszett():
    """R-11: eszett converted"""
    assert normalize_name("Straße") == "strasse"


def test_accents():
    """R-11: Accents removed"""
    assert normalize_name("café") == "cafe"


def test_special_chars():
    """R-11: Special chars replaced with spaces"""
    assert normalize_name("Hans-Jürgen") == "hans juergen"


def test_collapse_spaces():
    """R-11: Multiple spaces collapsed"""
    assert normalize_name("  Hans   Müller  ") == "hans mueller"


def test_full_name():
    """R-11: Full name normalization"""
    assert normalize_name("Björn Baumgartner") == "bjoern baumgartner"
