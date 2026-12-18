"""Testy ukryte: porównanie z przeglądem par, czas O(n), pamięć O(1)."""
import random

from rozwiazanie import najwiekszy_zbiornik
from testhelpers import szczyt_pamieci, w_czasie


def wzor(h):
    return max(((j - i) * min(h[i], h[j]) for i in range(len(h)) for j in range(i + 1, len(h))), default=0)


def test_losowe():
    rng = random.Random(36)
    for _ in range(1000):
        h = [rng.randint(0, 10) for _ in range(rng.randint(0, 10))]
        assert najwiekszy_zbiornik(h) == wzor(h), h


def test_czas_i_pamiec():
    rng = random.Random(37)
    h = [rng.randint(0, 10**6) for _ in range(500_000)]
    w_czasie(lambda: najwiekszy_zbiornik(h), 2.0, "wymagane O(n)")
    krotsza = h[:50_000]
    _, szczyt = szczyt_pamieci(lambda: najwiekszy_zbiornik(krotsza))
    assert szczyt < 50_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1)"
