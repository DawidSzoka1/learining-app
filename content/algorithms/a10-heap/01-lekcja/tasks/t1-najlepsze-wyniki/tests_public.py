"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najlepsze_wyniki():
    assert najlepsze_wyniki([3, 9, 4, 7, 1], 2) == [9, 7]
    assert najlepsze_wyniki([5, 5, 1], 2) == [5, 5]
    assert najlepsze_wyniki([2, 8], 5) == [8, 2]
    assert najlepsze_wyniki([4, 1, 3], 0) == []
    assert najlepsze_wyniki([], 3) == []
    assert najlepsze_wyniki([-5, -1, -3], 1) == [-1]
    assert najlepsze_wyniki([0.2, 0.9, 0.5, 0.7], 3) == [0.9, 0.7, 0.5]
