"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_ile_mniejszych_pozniej():
    assert ile_mniejszych_pozniej([5, 2, 6, 1]) == [2, 1, 1, 0]
    assert ile_mniejszych_pozniej([3, 3, 3]) == [0, 0, 0]
    assert ile_mniejszych_pozniej([-1, -2]) == [1, 0]
    assert ile_mniejszych_pozniej([]) == []
    assert ile_mniejszych_pozniej([1, 2, 3]) == [0, 0, 0]
    assert ile_mniejszych_pozniej([4, 3, 2, 1]) == [3, 2, 1, 0]
