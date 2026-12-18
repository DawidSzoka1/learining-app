"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najlepszy_zysk():
    assert najlepszy_zysk([5, 1, 1, 5]) == 10
    assert najlepszy_zysk([2, 7, 9, 3, 1]) == 12
    assert najlepszy_zysk([4, 10, 4]) == 10
    assert najlepszy_zysk([]) == 0
    assert najlepszy_zysk([7]) == 7
    assert najlepszy_zysk([3, 8]) == 8
    assert najlepszy_zysk([0, 0, 0]) == 0
    assert najlepszy_zysk([1, 2, 3, 1]) == 4
