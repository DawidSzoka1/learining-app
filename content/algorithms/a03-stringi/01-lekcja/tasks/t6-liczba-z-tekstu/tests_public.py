"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_liczba_z_tekstu():
    assert liczba_z_tekstu("  42") == 42
    assert liczba_z_tekstu("-17ms") == -17
    assert liczba_z_tekstu("abc 5") is None
    assert liczba_z_tekstu("007") == 7
    assert liczba_z_tekstu("3.9") == 3
    assert liczba_z_tekstu("+") is None
    assert liczba_z_tekstu("- 5") is None
    assert liczba_z_tekstu("--5") is None
    assert liczba_z_tekstu("") is None
    assert liczba_z_tekstu("-0") == 0
    assert liczba_z_tekstu("+120 s") == 120
