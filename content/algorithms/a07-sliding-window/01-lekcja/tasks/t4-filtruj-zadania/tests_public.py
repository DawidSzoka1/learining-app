"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_filtruj_zadania():
    assert filtruj_zadania([1, 2, 3, 11, 12, 12], 2, 10) == [True, True, False, True, True, False]
    assert filtruj_zadania([0, 0, 0], 2, 5) == [True, True, False]
    assert filtruj_zadania([1, 2, 3, 4], 1, 2) == [True, False, True, False]
    assert filtruj_zadania([], 3, 10) == []
    assert filtruj_zadania([7], 1, 1) == [True]
    assert filtruj_zadania([0, 1, 2, 3, 4], 3, 100) == [True, True, True, False, False]
    assert filtruj_zadania([0, 5, 9, 10, 15], 2, 10) == [True, True, False, True, True]
