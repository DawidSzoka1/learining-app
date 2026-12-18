"""Testy ukryte: porównanie z sumowaniem każdego okna od zera, wydajność O(n) niezależnie od k."""
import random

from rozwiazanie import najlepsze_okno
from testhelpers import w_czasie


def wzor(liczby, k):
    if len(liczby) < k:
        return None
    return max(sum(liczby[i : i + k]) for i in range(len(liczby) - k + 1))


def test_losowe():
    rng = random.Random(70)
    for _ in range(3000):
        liczby = [rng.randint(-10, 10) for _ in range(rng.randint(0, 12))]
        k = rng.randint(1, 13)
        kopia = list(liczby)
        assert najlepsze_okno(liczby, k) == wzor(liczby, k), (liczby, k)
        assert liczby == kopia, "lista wejściowa została zmieniona"


def test_wydajnosc():
    # n = 400 tys., k = 5000: liczenie sumy każdego okna od zera to ok. 2 mld dodawań.
    rng = random.Random(71)
    liczby = [rng.randint(0, 1000) for _ in range(400_000)]
    liczby[200_000:205_000] = [5000] * 5000
    assert w_czasie(lambda: najlepsze_okno(liczby, 5000), 1.0, "wymagane O(n)") == 25_000_000
    assert w_czasie(lambda: najlepsze_okno(liczby, 400_000), 1.0, "wymagane O(n)") == sum(liczby)
