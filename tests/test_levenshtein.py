# Levenshtein distance tests
def test_levenshtein():
    """Test Levenshtein distance function"""
    import main
    assert main.levenshtein("", "") == 0
    assert main.levenshtein("a", "") == 1
    assert main.levenshtein("", "a") == 1
    assert main.levenshtein("kitten", "sitting") == 3
    assert main.levenshtein("hello", "hello") == 0
    assert main.levenshtein("abc", "abc") == 0
    assert main.levenshtein("abc", "abd") == 1
    assert main.levenshtein("abc", "xbcd") == 2
