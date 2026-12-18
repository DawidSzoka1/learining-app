"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_dwa_najlepsze():
    assert dwa_najlepsze([3, 9, 4, 7]) == (9, 7)
    assert dwa_najlepsze([5, 5, 1]) == (5, 5)
    assert dwa_najlepsze([1, 2]) == (2, 1)
    assert dwa_najlepsze([-4, -1, -9]) == (-1, -4)
    assert dwa_najlepsze([7, 3, 7, 2]) == (7, 7)
