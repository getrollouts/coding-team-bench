# tests/test_utils.py - Tests for utils module

from utils import normalize, levenshtein, round2, format_amount, parse_date, date_to_str, member_id_sort_key


def test_normalize_basic():
    assert normalize("Hello World") == "hello world"


def test_normalize_umlauts():
    assert normalize("Müller") == "mueller"
    assert normalize("Sänger") == "saenger"
    assert normalize("Straße") == "strasse"


def test_normalize_accents():
    assert normalize("café") == "cafe"


def test_normalize_special_chars():
    assert normalize("Müller & Sohn") == "mueller sohn"


def test_levenshtein_same():
    assert levenshtein("abc", "abc") == 0


def test_levenshtein_one_diff():
    assert levenshtein("abc", "abd") == 1


def test_levenshtein_empty():
    assert levenshtein("", "abc") == 3
    assert levenshtein("abc", "") == 3


def test_levenshtein_full_diff():
    assert levenshtein("abc", "xyz") == 3


def test_round2_basic():
    assert round2(1.5) == 1.50
    assert round2(2.995) == 3.00


def test_format_amount_basic():
    assert format_amount(120) == "120.00"
    assert format_amount(0) == "0.00"
    assert format_amount(60.5) == "60.50"


def test_parse_date_valid():
    assert parse_date("2026-01-15") == (2026, 1, 15)


def test_parse_date_invalid():
    result = parse_date("invalid")
    assert result is None


def test_parse_date_empty():
    result = parse_date("")
    assert result is None


def test_date_to_str_basic():
    assert date_to_str(2026, 1, 15) == "2026-01-15"


def test_member_id_sort_key_basic():
    assert member_id_sort_key("M1234") == 1234
    assert member_id_sort_key("M99") == 99


def test_member_id_sort_key_order():
    assert member_id_sort_key("M100") > member_id_sort_key("M99")
