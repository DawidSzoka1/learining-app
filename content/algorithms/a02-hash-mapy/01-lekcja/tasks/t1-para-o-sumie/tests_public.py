"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_para_o_sumie():
    assert para_o_sumie([2, 7, 11, 15], 9) == (0, 1)
    assert para_o_sumie([3, 2, 4], 6) == (1, 2)
    assert para_o_sumie([3, 3], 6) == (0, 1)
    assert para_o_sumie([1, 2, 3], 7) is None
    assert para_o_sumie([5], 10) is None
    assert para_o_sumie([-3, 4, 3, 90], 0) == (0, 2)
    assert para_o_sumie([], 1) is None
