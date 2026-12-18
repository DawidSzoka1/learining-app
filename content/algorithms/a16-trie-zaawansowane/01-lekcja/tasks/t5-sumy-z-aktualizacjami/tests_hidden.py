"""Testy ukryte: losowe operacje porównane ze zwykłą listą, wydajność O(log n) na operację."""
import random

from rozwiazanie import SumyPrzedzialow
from testhelpers import w_czasie


def test_losowe_operacje():
    rng = random.Random(1609)
    for _ in range(300):
        n = rng.randint(1, 20)
        liczby = [rng.randint(-10, 10) for _ in range(n)]
        kopia = list(liczby)
        s = SumyPrzedzialow(liczby)
        assert liczby == kopia, "lista wejściowa została zmieniona"
        wzor = list(liczby)
        for _ in range(40):
            if rng.random() < 0.4:
                i, v = rng.randrange(n), rng.randint(-10, 10)
                s.zmien(i, v)
                wzor[i] = v
            else:
                a = rng.randrange(n)
                b = rng.randrange(a, n)
                assert s.suma(a, b) == sum(wzor[a : b + 1]), (wzor, a, b)
        assert liczby == kopia, "struktura nie może zmieniać listy przekazanej do konstruktora"


def test_dwie_niezalezne_struktury():
    a = SumyPrzedzialow([1, 2, 3])
    b = SumyPrzedzialow([10, 20, 30])
    a.zmien(0, 100)
    assert b.suma(0, 2) == 60 and a.suma(0, 2) == 105


def test_wydajnosc():
    rng = random.Random(1610)
    n = 100_000
    liczby = [rng.randint(0, 1000) for _ in range(n)]
    operacje = []
    for _ in range(30_000):
        if rng.random() < 0.5:
            operacje.append((0, rng.randrange(n), rng.randint(0, 1000)))
        else:
            a, b = sorted((rng.randrange(n), rng.randrange(n)))
            operacje.append((1, a, b))

    def scenariusz():
        s = SumyPrzedzialow(liczby)
        wyniki = []
        for typ, x, y in operacje:
            if typ == 0:
                s.zmien(x, y)
            else:
                wyniki.append(s.suma(x, y))
        return wyniki

    wyniki = w_czasie(scenariusz, 2.0, "wymagane O(log n) na operację")
    assert len(wyniki) > 12_000 and all(w >= 0 for w in wyniki)
