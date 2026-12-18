"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_znajdz():
    assert znajdz([3, 8, 15, 21, 40], 21) == 3
    assert znajdz([3, 8, 15, 21, 40], 10) == -1
    assert znajdz([], 5) == -1
    assert znajdz([7], 7) == 0
    assert znajdz([3, 8, 15, 21, 40], 3) == 0
    assert znajdz([3, 8, 15, 21, 40], 40) == 4
    assert znajdz([-9, -4, 0, 6], -4) == 1
    assert znajdz([3, 8, 15, 21, 40], 41) == -1
