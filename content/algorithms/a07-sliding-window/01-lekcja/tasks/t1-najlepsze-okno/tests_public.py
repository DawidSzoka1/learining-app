"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najlepsze_okno():
    assert najlepsze_okno([4, 2, 9, 7, 1], 2) == 16
    assert najlepsze_okno([4, 2, 9, 7, 1], 5) == 23
    assert najlepsze_okno([-5, -2, -8, -1], 2) == -7
    assert najlepsze_okno([1], 2) is None
    assert najlepsze_okno([], 1) is None
    assert najlepsze_okno([6], 1) == 6
    assert najlepsze_okno([3, 3, 3, 3], 3) == 9
    assert najlepsze_okno([1, 0, 0, 0, 5], 1) == 5
