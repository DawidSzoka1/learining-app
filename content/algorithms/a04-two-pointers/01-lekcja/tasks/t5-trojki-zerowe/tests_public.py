"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_trojki_zerowe():
    assert trojki_zerowe([3, -2, -1, 0, 2, -2]) == [(-2, -1, 3), (-2, 0, 2)]
    assert trojki_zerowe([0, 0, 0, 0]) == [(0, 0, 0)]
    assert trojki_zerowe([1, 2, -4]) == []
    assert trojki_zerowe([]) == []
    assert trojki_zerowe([5, -5]) == []
    assert trojki_zerowe([-4, 2, 2, 2, -1, -1]) == [(-4, 2, 2), (-1, -1, 2)]
