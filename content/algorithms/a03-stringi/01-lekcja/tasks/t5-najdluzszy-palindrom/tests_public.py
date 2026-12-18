"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najdluzszy_palindrom():
    assert najdluzszy_palindrom("xabbay") == "abba"
    assert najdluzszy_palindrom("banana") == "anana"
    assert najdluzszy_palindrom("abc") == "a"
    assert najdluzszy_palindrom("") == ""
    assert najdluzszy_palindrom("k") == "k"
    assert najdluzszy_palindrom("aaaa") == "aaaa"
    assert najdluzszy_palindrom("Aa") == "A"
