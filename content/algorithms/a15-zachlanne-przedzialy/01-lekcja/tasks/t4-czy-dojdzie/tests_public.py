"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_czy_dojdzie():
    assert czy_dojdzie([2, 3, 1, 1, 4]) is True
    assert czy_dojdzie([3, 2, 1, 0, 4]) is False
    assert czy_dojdzie([0]) is True
    assert czy_dojdzie([0, 1]) is False
    assert czy_dojdzie([1, 1, 1, 0]) is True
    assert czy_dojdzie([2, 0, 0]) is True
