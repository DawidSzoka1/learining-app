"""Testy ukryte: porównanie z przeglądem par (najmniejsza pierwsza cena), pamięć O(1), czas O(n)."""
import random

from rozwiazanie import para_cen
from testhelpers import szczyt_pamieci, w_czasie


def wzor(ceny, budzet):
    pary = [(ceny[i], ceny[j]) for i in range(len(ceny)) for j in range(i + 1, len(ceny)) if ceny[i] + ceny[j] == budzet]
    return min(pary) if pary else None


def test_losowe():
    rng = random.Random(31)
    for _ in range(1000):
        ceny = sorted(rng.randint(1, 12) for _ in range(rng.randint(0, 9)))
        budzet = rng.randint(2, 24)
        assert para_cen(ceny, budzet) == wzor(ceny, budzet), (ceny, budzet)


def test_pamiec_i_czas():
    ceny = list(range(1, 400_001))
    _, szczyt = szczyt_pamieci(lambda: para_cen(ceny, 10**9))
    assert szczyt < 50_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1) (bez zbioru i słownika)"
    assert w_czasie(lambda: para_cen(ceny, 799_999), 1.5, "wymagane O(n)") == (399_999, 400_000)
