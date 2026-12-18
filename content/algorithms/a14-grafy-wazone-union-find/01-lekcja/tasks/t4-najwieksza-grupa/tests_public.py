"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najwieksza_grupa():
    assert najwieksza_grupa(5, [(0, 1), (2, 3), (1, 0), (3, 1), (4, 4)]) == [2, 2, 2, 4, 4]
    assert najwieksza_grupa(3, [(0, 0)]) == [1]
    assert najwieksza_grupa(4, []) == []
    assert najwieksza_grupa(2, [(0, 1)]) == [2]
    assert najwieksza_grupa(4, [(0, 1), (1, 2), (2, 3)]) == [2, 3, 4]
    assert najwieksza_grupa(6, [(0, 1), (2, 3), (4, 5), (1, 2)]) == [2, 2, 2, 4]
    assert najwieksza_grupa(3, [(0, 1), (0, 1), (1, 0)]) == [2, 2, 2]
