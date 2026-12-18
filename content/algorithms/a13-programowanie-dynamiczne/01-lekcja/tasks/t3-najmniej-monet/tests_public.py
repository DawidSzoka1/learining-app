"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_min_monet():
    assert min_monet([1, 2, 5], 11) == 3
    assert min_monet([1, 3, 4], 6) == 2
    assert min_monet([2], 3) == -1
    assert min_monet([5], 0) == 0
    assert min_monet([1], 7) == 7
    assert min_monet([2, 5], 1) == -1
    assert min_monet([9, 6, 5, 1], 11) == 2
    assert min_monet([3, 7], 5) == -1
