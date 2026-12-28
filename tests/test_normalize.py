# R-11: Normalized names tests
def test_normalize():
    """R-11: Normalization rules"""
    import main
    # Lowercase
    assert main.normalize("HELLO") == "hello"
    # ä -> ae
    assert main.normalize("Müller") == "mueller"
    # ö -> oe
    assert main.normalize("Mönch") == "moench"
    # ü -> ue
    assert main.normalize("Über") == "ueber"
    # ß -> ss
    assert main.normalize("Straße") == "strasse"
    # Accents removed
    assert main.normalize("café") == "cafe"
    # Special chars replaced by spaces
    assert main.normalize("John D.") == "john d"
    # Spaces collapsed
    assert main.normalize("John   Doe") == "john doe"
    # No leading/trailing space
    assert main.normalize("  John Doe  ") == "john doe"
    # Empty
    assert main.normalize("") == ""
    assert main.normalize(None) == ""
