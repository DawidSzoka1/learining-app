"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najwiecej_spotkan():
    przyklad = [(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11), (8, 12), (2, 14), (12, 16)]
    assert najwiecej_spotkan(przyklad) == 4
    assert najwiecej_spotkan([(0, 10), (1, 2), (3, 4)]) == 2
    assert najwiecej_spotkan([(1, 2), (2, 3), (3, 4)]) == 3
    assert najwiecej_spotkan([(1, 5)]) == 1
    assert najwiecej_spotkan([]) == 0
