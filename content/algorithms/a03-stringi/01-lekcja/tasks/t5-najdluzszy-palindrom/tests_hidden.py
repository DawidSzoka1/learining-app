"""Testy ukryte: porównanie z przeglądem wszystkich fragmentów (najwcześniejszy przy remisie)."""
import random

from rozwiazanie import najdluzszy_palindrom
from testhelpers import w_czasie


def wzor(t):
    best = ""
    for i in range(len(t)):
        for j in range(i + 1, len(t) + 1):
            f = t[i:j]
            if f == f[::-1] and len(f) > len(best):
                best = f
    return best


def test_losowe():
    rng = random.Random(24)
    for _ in range(1000):
        t = "".join(rng.choice("abA") for _ in range(rng.randint(0, 12)))
        assert najdluzszy_palindrom(t) == wzor(t), t


def test_wydajnosc():
    t = "ab" * 1000 + "c" + "x" * 2000
    assert w_czasie(lambda: najdluzszy_palindrom(t), 3.0, "wymagane O(n²) albo lepiej") == "x" * 2000
