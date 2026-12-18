"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_koszt_dobudowy():
    assert koszt_dobudowy(4, [(0, 1)], [(1, 2, 5), (2, 3, 2), (0, 2, 3), (1, 3, 9)]) == 5
    assert koszt_dobudowy(3, [(0, 1), (1, 2)], [(0, 2, 7)]) == 0
    assert koszt_dobudowy(3, [], [(0, 1, 4)]) == -1
    assert koszt_dobudowy(1, [], []) == 0
    assert koszt_dobudowy(2, [], [(0, 1, 8), (1, 0, 3)]) == 3
    assert koszt_dobudowy(3, [], [(0, 1, 1), (1, 2, 1), (0, 2, 1)]) == 2
    assert koszt_dobudowy(4, [(0, 1), (2, 3)], [(0, 1, 1), (1, 2, 6), (0, 3, 4)]) == 4
    assert koszt_dobudowy(4, [(0, 1), (2, 3)], [(0, 1, 1), (2, 3, 1)]) == -1
