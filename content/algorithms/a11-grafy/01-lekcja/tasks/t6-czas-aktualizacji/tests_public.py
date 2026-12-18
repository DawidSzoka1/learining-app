"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_czas_aktualizacji():
    assert czas_aktualizacji([[2, 1, 1], [1, 1, 0], [0, 1, 1]]) == 4
    assert czas_aktualizacji([[2, 1, 1, 1, 2]]) == 2
    assert czas_aktualizacji([[2, 1, 1], [0, 1, 1], [1, 0, 1]]) == -1
    assert czas_aktualizacji([[0, 2]]) == 0
    assert czas_aktualizacji([]) == 0
    assert czas_aktualizacji([[1]]) == -1
    assert czas_aktualizacji([[0, 0], [0, 0]]) == 0
    assert czas_aktualizacji([[1, 1, 1], [1, 2, 1], [1, 1, 1]]) == 2
