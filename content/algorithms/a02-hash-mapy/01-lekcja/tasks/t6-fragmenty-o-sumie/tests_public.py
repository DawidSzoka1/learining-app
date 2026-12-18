"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_fragmenty_o_sumie():
    assert fragmenty_o_sumie([1, 2, 3], 3) == 2
    assert fragmenty_o_sumie([1, -1, 1, -1], 0) == 4
    assert fragmenty_o_sumie([0, 0], 0) == 3
    assert fragmenty_o_sumie([], 0) == 0
    assert fragmenty_o_sumie([5], 5) == 1
    assert fragmenty_o_sumie([2, 4, 6], 5) == 0
