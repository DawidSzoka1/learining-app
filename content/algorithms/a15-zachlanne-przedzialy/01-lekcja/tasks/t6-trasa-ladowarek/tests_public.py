"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_start_trasy():
    assert start_trasy([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]) == 3
    assert start_trasy([2, 3, 4], [3, 4, 3]) == -1
    assert start_trasy([5], [5]) == 0
    assert start_trasy([1, 1], [1, 1]) == 0
    assert start_trasy([0, 4], [2, 2]) == 1
    assert start_trasy([3, 1, 1], [1, 2, 2]) == 0
