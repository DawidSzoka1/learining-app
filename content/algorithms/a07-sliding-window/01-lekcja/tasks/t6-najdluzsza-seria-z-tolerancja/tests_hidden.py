"""Testy ukryte: porównanie z przeglądem wszystkich fragmentów, czas O(n), pamięć O(1)."""
import random

from rozwiazanie import najdluzsza_seria_z_tolerancja
from testhelpers import szczyt_pamieci, w_czasie


def wzor(wyniki, k):
    n = len(wyniki)
    return max((j - i for i in range(n + 1) for j in range(i, n + 1) if wyniki[i:j].count(False) <= k), default=0)


def test_losowe():
    rng = random.Random(77)
    for _ in range(2000):
        wyniki = [rng.random() < 0.6 for _ in range(rng.randint(0, 12))]
        k = rng.randint(0, 4)
        kopia = list(wyniki)
        assert najdluzsza_seria_z_tolerancja(wyniki, k) == wzor(wyniki, k), (wyniki, k)
        assert wyniki == kopia, "lista wejściowa została zmieniona"


def test_wydajnosc():
    rng = random.Random(78)
    n = 500_000
    wyniki = [rng.random() < 0.9 for _ in range(n)]
    w_czasie(lambda: najdluzsza_seria_z_tolerancja(wyniki, 1000), 1.5, "wymagane O(n)")
    same_bledy = [False] * n
    assert w_czasie(lambda: najdluzsza_seria_z_tolerancja(same_bledy, 100_000), 1.5, "wymagane O(n)") == 100_000


def test_wydajnosc_pamiec():
    rng = random.Random(79)
    wyniki = [rng.random() < 0.7 for _ in range(100_000)]
    _, szczyt = szczyt_pamieci(lambda: najdluzsza_seria_z_tolerancja(wyniki, 50))
    assert szczyt < 50_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1) (bez listy pozycji błędów)"
