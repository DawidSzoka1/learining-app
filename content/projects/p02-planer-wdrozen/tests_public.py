"""Testy publiczne (przykłady z treści)."""

from rozwiazanie import *  # noqa: F403

CZASY = [3, 2, 4, 1, 2, 5]
ZAL = [(4, 0), (1, 0), (1, 2), (0, 3), (2, 3), (2, 5)]


def jest_cyklem(cykl, zaleznosci):
    krawedzie = set(zaleznosci)
    return (
        cykl is not None
        and len(cykl) >= 2
        and len(set(cykl)) == len(cykl)
        and all((cykl[i], cykl[(i + 1) % len(cykl)]) in krawedzie for i in range(len(cykl)))
    )


def test_kolejnosc():
    assert kolejnosc(6, ZAL) == [1, 2, 4, 0, 3, 5]
    assert kolejnosc(3, []) == [0, 1, 2]
    assert kolejnosc(3, [(0, 1), (1, 2), (2, 0)]) is None


def test_czas_minimalny():
    assert czas_minimalny(6, CZASY, ZAL) == 11
    assert czas_minimalny(2, [5, 7], []) == 7
    assert czas_minimalny(3, [1, 1, 1], [(0, 1), (1, 2), (2, 0)]) is None


def test_harmonogram():
    assert harmonogram(6, CZASY, ZAL, 1) == [8, 0, 2, 11, 6, 12]
    assert harmonogram(6, CZASY, ZAL, 2) == [2, 0, 2, 6, 0, 6]
    assert harmonogram(3, [1, 1, 1], [(0, 1), (1, 2), (2, 0)], 2) is None


def test_znajdz_cykl():
    assert znajdz_cykl(6, ZAL) is None
    zal = [(0, 1), (1, 2), (2, 0), (3, 0)]
    assert jest_cyklem(znajdz_cykl(4, zal), zal)
