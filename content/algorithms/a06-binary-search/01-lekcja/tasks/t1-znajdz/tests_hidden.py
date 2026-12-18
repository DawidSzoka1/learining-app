"""Testy ukryte: porównanie z przeszukaniem liniowym, przypadki brzegowe, wydajność O(log n)."""
import random

from rozwiazanie import znajdz
from testhelpers import w_czasie


def wzor(identyfikatory, szukany):
    for i, x in enumerate(identyfikatory):
        if x == szukany:
            return i
    return -1


def test_losowe():
    rng = random.Random(60)
    for _ in range(3000):
        ids = sorted(rng.sample(range(-20, 21), rng.randint(0, 12)))
        szukany = rng.randint(-22, 22)
        assert znajdz(ids, szukany) == wzor(ids, szukany), (ids, szukany)


def test_kazdy_element_i_luki():
    ids = list(range(0, 200, 7))
    for i, x in enumerate(ids):
        assert znajdz(ids, x) == i
        assert znajdz(ids, x + 1) == -1
    assert znajdz(ids, -1) == -1
    assert znajdz([1, 2], 2) == 1
    assert znajdz([1, 2], 0) == -1


def test_wydajnosc():
    # 2000 zapytań do listy z milionem elementów: O(log n) to ok. 40 tys. kroków,
    # przeszukanie liniowe (także lista.index albo `in`) to miliardy porównań.
    ids = list(range(0, 3_000_000, 3))
    rng = random.Random(61)
    zapytania = [rng.randrange(len(ids)) for _ in range(2000)]
    wyniki = w_czasie(lambda: [znajdz(ids, ids[i]) for i in zapytania], 1.0, "wymagane O(log n)")
    assert wyniki == zapytania
    assert w_czasie(lambda: [znajdz(ids, 3 * i + 1) for i in zapytania], 1.0, "wymagane O(log n)") == [-1] * 2000
