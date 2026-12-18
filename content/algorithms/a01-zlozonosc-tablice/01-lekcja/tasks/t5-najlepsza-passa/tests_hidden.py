"""Testy ukryte: porównanie z przeglądem wszystkich okresów i wydajność O(n)."""
import random

from rozwiazanie import najlepsza_passa
from testhelpers import w_czasie


def wzor(z):
    if not z:
        return 0
    return max(sum(z[i:j]) for i in range(len(z)) for j in range(i + 1, len(z) + 1))


def test_losowe():
    rng = random.Random(6)
    for _ in range(400):
        z = [rng.randint(-10, 10) for _ in range(rng.randint(0, 12))]
        assert najlepsza_passa(z) == wzor(z), z


def test_wydajnosc():
    rng = random.Random(7)
    z = [rng.randint(-100, 100) for _ in range(300_000)]
    w_czasie(lambda: najlepsza_passa(z), 2.0, "wymagane O(n)")
