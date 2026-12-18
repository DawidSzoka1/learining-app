"""Testy ukryte: porównanie z przeglądem wszystkich fragmentów i wydajność O(n)."""
import random

from rozwiazanie import fragmenty_o_sumie
from testhelpers import w_czasie


def wzor(liczby, cel):
    return sum(1 for i in range(len(liczby)) for j in range(i + 1, len(liczby) + 1) if sum(liczby[i:j]) == cel)


def test_losowe():
    rng = random.Random(16)
    for _ in range(500):
        liczby = [rng.randint(-3, 3) for _ in range(rng.randint(0, 10))]
        cel = rng.randint(-4, 4)
        assert fragmenty_o_sumie(liczby, cel) == wzor(liczby, cel), (liczby, cel)


def test_wydajnosc():
    n = 200_000
    liczby = [0] * n
    # same zera i cel 0: każdy fragment się liczy, wynik n(n+1)/2
    assert w_czasie(lambda: fragmenty_o_sumie(liczby, 0), 2.0, "wymagane O(n)") == n * (n + 1) // 2
