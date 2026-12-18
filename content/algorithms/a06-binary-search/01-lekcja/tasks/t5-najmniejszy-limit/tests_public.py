"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najmniejszy_limit():
    assert najmniejszy_limit([7, 2, 5, 10, 8], 2) == 18
    assert najmniejszy_limit([1, 2, 3, 4, 5], 5) == 5
    assert najmniejszy_limit([1, 2, 3, 4, 5], 1) == 15
    assert najmniejszy_limit([], 3) == 0
    assert najmniejszy_limit([9], 4) == 9
    assert najmniejszy_limit([1, 4, 4], 3) == 4
    assert najmniejszy_limit([3, 3, 3, 3], 2) == 6
