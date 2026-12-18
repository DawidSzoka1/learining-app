"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najmniej_skokow():
    assert najmniej_skokow([2, 3, 1, 1, 4]) == 2
    assert najmniej_skokow([2, 3, 0, 1, 4]) == 2
    assert najmniej_skokow([1, 1, 1, 1]) == 3
    assert najmniej_skokow([7]) == 0
    assert najmniej_skokow([5, 0, 0, 0, 0, 0]) == 1
    assert najmniej_skokow([1, 4, 1, 1, 1, 1]) == 2
