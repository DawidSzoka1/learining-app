"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_nawiasy_poprawne():
    assert nawiasy_poprawne("{[()]}") is True
    assert nawiasy_poprawne("f(a[0]) { return 1 }") is True
    assert nawiasy_poprawne("([)]") is False
    assert nawiasy_poprawne("") is True
    assert nawiasy_poprawne("((") is False
    assert nawiasy_poprawne(")(") is False
    assert nawiasy_poprawne("]") is False
    assert nawiasy_poprawne("bez nawiasow") is True
    assert nawiasy_poprawne("(]") is False
