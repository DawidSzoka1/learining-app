"""Testy ukryte: wszystkie obroty losowych list, wydajność O(log n)."""
import random

from rozwiazanie import indeks_najmniejszego
from testhelpers import w_czasie


def wzor(bufor):
    return bufor.index(min(bufor)) if bufor else -1


def test_wszystkie_obroty():
    rng = random.Random(65)
    for _ in range(300):
        posortowana = sorted(rng.sample(range(-50, 50), rng.randint(1, 12)))
        for k in range(len(posortowana)):
            bufor = posortowana[k:] + posortowana[:k]
            assert indeks_najmniejszego(bufor) == wzor(bufor), bufor


def test_wydajnosc():
    # 3 duże bufory, po 400 zapytań: min() i index() to O(n) na każde zapytanie
    n = 1_000_000
    bufory = [list(range(k, n)) + list(range(k)) for k in (1, n // 3, n - 1)]
    for bufor in bufory:
        oczekiwany = n - bufor[0]
        assert w_czasie(lambda: [indeks_najmniejszego(bufor) for _ in range(400)], 1.0, "wymagane O(log n)") == [oczekiwany] * 400
