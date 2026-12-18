"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_sumy_w_zakresach():
    assert sumy_w_zakresach([4, 2, 7, 1], [(0, 1), (1, 3), (2, 2)]) == [6, 10, 7]
    assert sumy_w_zakresach([5], [(0, 0)]) == [5]
    assert sumy_w_zakresach([1, 2, 3], []) == []
    assert sumy_w_zakresach([1, 2, 3, 4, 5], [(0, 4)]) == [15]
