"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najtansza_trasa():
    loty = [(0, 1, 100), (1, 2, 100), (2, 3, 100), (0, 3, 500)]
    assert najtansza_trasa(4, loty, 0, 3, 0) == 500
    assert najtansza_trasa(4, loty, 0, 3, 1) == 500
    assert najtansza_trasa(4, loty, 0, 3, 2) == 300
    assert najtansza_trasa(3, [(0, 1, 5)], 0, 2, 5) == -1
    assert najtansza_trasa(3, [(0, 1, 1), (1, 2, 1), (0, 2, 10)], 0, 2, 0) == 10
    assert najtansza_trasa(3, [(0, 1, 1), (1, 2, 1), (0, 2, 10)], 0, 2, 1) == 2
    assert najtansza_trasa(2, [(0, 1, 7)], 0, 0, 0) == 0
    assert najtansza_trasa(2, [(0, 1, 7)], 1, 0, 3) == -1
