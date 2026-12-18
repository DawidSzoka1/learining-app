"""Testy ukryte: porównanie z wersją przez sortowanie i wydajność."""
import random

from rozwiazanie import najdluzszy_ciag_numerow
from testhelpers import w_czasie


def wzor(numery):
    s = sorted(set(numery))
    best = cur = 0
    for i, x in enumerate(s):
        cur = cur + 1 if i and x == s[i - 1] + 1 else 1
        best = max(best, cur)
    return best


def test_losowe():
    rng = random.Random(15)
    for _ in range(500):
        numery = [rng.randint(-10, 10) for _ in range(rng.randint(0, 15))]
        assert najdluzszy_ciag_numerow(numery) == wzor(numery), numery


def test_wydajnosc():
    # Jeden długi ciąg w odwróconej kolejności: sprawdzanie każdego startu do końca daje O(n²).
    numery = list(range(300_000, 0, -1))
    assert w_czasie(lambda: najdluzszy_ciag_numerow(numery), 2.0, "wymagane O(n)") == 300_000
