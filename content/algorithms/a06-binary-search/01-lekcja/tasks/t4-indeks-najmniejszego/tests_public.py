"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_indeks_najmniejszego():
    assert indeks_najmniejszego([40, 50, 10, 20, 30]) == 2
    assert indeks_najmniejszego([10, 20, 30]) == 0
    assert indeks_najmniejszego([2, 1]) == 1
    assert indeks_najmniejszego([]) == -1
    assert indeks_najmniejszego([7]) == 0
    assert indeks_najmniejszego([20, 30, 40, 50, 10]) == 4
    assert indeks_najmniejszego([-5, 0, 3, -20, -10]) == 3
