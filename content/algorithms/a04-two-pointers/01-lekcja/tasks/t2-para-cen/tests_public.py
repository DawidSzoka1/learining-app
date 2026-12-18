"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_para_cen():
    assert para_cen([10, 20, 35, 50, 70], 85) == (35, 50)
    assert para_cen([5, 5, 8], 10) == (5, 5)
    assert para_cen([1, 2, 3], 10) is None
    assert para_cen([1, 2, 3, 4], 5) == (1, 4)
    assert para_cen([], 5) is None
    assert para_cen([5], 5) is None
    assert para_cen([4, 6, 9], 8) is None
