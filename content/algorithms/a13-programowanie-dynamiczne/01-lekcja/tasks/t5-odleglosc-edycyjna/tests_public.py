"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_odleglosc():
    assert odleglosc("kot", "kto") == 2
    assert odleglosc("horse", "ros") == 3
    assert odleglosc("", "abc") == 3
    assert odleglosc("status", "status") == 0
    assert odleglosc("abc", "") == 3
    assert odleglosc("", "") == 0
    assert odleglosc("intention", "execution") == 5
    assert odleglosc("gti", "git") == 2
    assert odleglosc("a", "b") == 1
