"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najwiekszy_obszar():
    assert najwiekszy_obszar([[1, 1, 0], [0, 1, 0], [0, 0, 1]]) == 3
    assert najwiekszy_obszar([[1, 0], [0, 1]]) == 1
    assert najwiekszy_obszar([[0, 0]]) == 0
    assert najwiekszy_obszar([]) == 0
    assert najwiekszy_obszar([[1]]) == 1
    assert najwiekszy_obszar([[1, 1, 1], [1, 1, 1]]) == 6
    assert najwiekszy_obszar([[1, 0, 1, 1], [1, 0, 0, 1], [0, 0, 1, 1], [1, 0, 1, 0]]) == 6
