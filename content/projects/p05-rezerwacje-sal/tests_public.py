"""Testy publiczne (przykłady z treści)."""

from rozwiazanie import *  # noqa: F403

SPOTKANIA = [(9, 10), (9, 12), (10, 11), (10, 12), (11, 13), (12, 14), (13, 15)]


def test_minimalna_liczba_sal():
    assert minimalna_liczba_sal(SPOTKANIA) == 3
    assert minimalna_liczba_sal([(1, 2), (2, 3)]) == 1
    assert minimalna_liczba_sal([]) == 0


def test_przydziel_sale():
    assert przydziel_sale(SPOTKANIA) == [0, 1, 0, 2, 0, 1, 0]
    assert przydziel_sale([(5, 6), (1, 9)]) == [1, 0]


def test_wolne_okna():
    assert wolne_okna(SPOTKANIA, 8, 18, 1) == [(8, 9), (15, 18)]
    assert wolne_okna(SPOTKANIA, 8, 18, 2) == [(15, 18)]
    assert wolne_okna([(1, 3), (6, 8)], 0, 10, 2) == [(3, 6), (8, 10)]
    assert wolne_okna([], 0, 5, 5) == [(0, 5)]


def test_kalendarz():
    k = Kalendarz()
    assert k.rezerwuj(10, 12) is True
    assert k.rezerwuj(12, 13) is True
    assert k.rezerwuj(11, 13) is False
    assert k.rezerwuj(8, 10) is True
    assert k.ile_kolizji(9, 12) == 2
    assert k.ile_kolizji(13, 20) == 0
    assert k.anuluj(10) is True
    assert k.anuluj(10) is False
    assert k.rezerwuj(11, 12) is True
    assert k.ile_kolizji(0, 100) == 3
