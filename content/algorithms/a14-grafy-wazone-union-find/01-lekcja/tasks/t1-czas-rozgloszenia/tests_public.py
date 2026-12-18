"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_czas_rozgloszenia():
    assert czas_rozgloszenia(4, [(0, 1, 5), (0, 2, 1), (2, 1, 2), (1, 3, 1)], 0) == 4
    assert czas_rozgloszenia(3, [(0, 1, 4)], 0) == -1
    assert czas_rozgloszenia(2, [(0, 1, 4)], 1) == -1
    assert czas_rozgloszenia(1, [], 0) == 0
    assert czas_rozgloszenia(2, [(0, 1, 9), (0, 1, 3)], 0) == 3
    assert czas_rozgloszenia(3, [(1, 0, 2), (1, 2, 7)], 1) == 7
    assert czas_rozgloszenia(3, [(0, 1, 0), (1, 2, 0)], 0) == 0
    # Mniej krawędzi nie znaczy szybciej: 0 -> 3 wprost trwa 10, a przez 1 i 2 tylko 3.
    assert czas_rozgloszenia(4, [(0, 3, 10), (0, 1, 1), (1, 2, 1), (2, 3, 1)], 0) == 3
