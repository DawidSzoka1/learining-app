"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_max_wartosc():
    assert max_wartosc([1, 3, 4, 5], [1, 4, 5, 7], 7) == 9
    assert max_wartosc([5, 4, 4], [10, 7, 7], 8) == 14
    assert max_wartosc([10], [100], 5) == 0
    assert max_wartosc([], [], 10) == 0
    assert max_wartosc([2], [3], 2) == 3
    assert max_wartosc([2], [3], 10) == 3
    assert max_wartosc([1, 2, 3], [6, 10, 12], 5) == 22
    assert max_wartosc([3, 3], [5, 5], 0) == 0
