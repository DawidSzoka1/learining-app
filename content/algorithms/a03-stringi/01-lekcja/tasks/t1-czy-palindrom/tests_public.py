"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_czy_palindrom():
    assert czy_palindrom("Kobyła ma mały bok.") is True
    assert czy_palindrom("A to kanapa pana Kota") is True
    assert czy_palindrom("kot i kot!") is False
    assert czy_palindrom("") is True
    assert czy_palindrom("?!") is True
    assert czy_palindrom("1a2") is False
    assert czy_palindrom("x") is True
