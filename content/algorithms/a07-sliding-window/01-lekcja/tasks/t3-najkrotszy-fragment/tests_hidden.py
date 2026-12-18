"""Testy ukryte: porównanie z przeglądem wszystkich fragmentów, wydajność O(n)."""
import random

from rozwiazanie import najkrotszy_fragment
from testhelpers import w_czasie


def wzor(liczby, prog):
    n = len(liczby)
    dlugosci = [j - i for i in range(n) for j in range(i + 1, n + 1) if sum(liczby[i:j]) >= prog]
    return min(dlugosci, default=0)


def test_losowe():
    rng = random.Random(73)
    for _ in range(2000):
        liczby = [rng.randint(1, 9) for _ in range(rng.randint(0, 12))]
        prog = rng.randint(1, 40)
        assert najkrotszy_fragment(liczby, prog) == wzor(liczby, prog), (liczby, prog)


def test_wydajnosc():
    # same jedynki i próg 100 tys.: od każdego początku trzeba dojść 100 tys. kroków, jeśli liczysz od zera
    n = 300_000
    jedynki = [1] * n
    assert w_czasie(lambda: najkrotszy_fragment(jedynki, 100_000), 1.0, "wymagane O(n)") == 100_000
    assert w_czasie(lambda: najkrotszy_fragment(jedynki, n + 1), 1.0, "wymagane O(n)") == 0
