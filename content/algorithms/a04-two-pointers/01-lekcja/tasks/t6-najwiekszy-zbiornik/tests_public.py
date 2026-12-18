"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najwiekszy_zbiornik():
    assert najwiekszy_zbiornik([3, 1, 2, 5, 2, 4]) == 15
    assert najwiekszy_zbiornik([4, 3, 2, 1, 4]) == 16
    assert najwiekszy_zbiornik([1, 1]) == 1
    assert najwiekszy_zbiornik([]) == 0
    assert najwiekszy_zbiornik([9]) == 0
    assert najwiekszy_zbiornik([1, 8, 8, 1]) == 8
    assert najwiekszy_zbiornik([0, 5, 0]) == 0
