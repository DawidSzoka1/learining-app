"""Testy ukryte: porównanie z przeglądem wszystkich podziałów, wydajność O(n log S)."""
import random
from functools import lru_cache
from itertools import accumulate

from rozwiazanie import najmniejszy_limit
from testhelpers import w_czasie


def wzor(tokeny, k):
    # Niezależna wersja: programowanie dynamiczne po wszystkich podziałach na ciągłe paczki.
    if not tokeny:
        return 0
    pref = [0] + list(accumulate(tokeny))
    n = len(tokeny)

    @lru_cache(maxsize=None)
    def najlepszy(i, paczki):
        # najmniejszy możliwy maksymalny rozmiar paczki dla tokeny[i:] w najwyżej `paczki` paczkach
        if i == n:
            return 0
        if paczki == 0:
            return float("inf")
        return min(max(pref[j] - pref[i], najlepszy(j, paczki - 1)) for j in range(i + 1, n + 1))

    return najlepszy(0, k)


def test_losowe():
    rng = random.Random(66)
    for _ in range(1500):
        tokeny = [rng.randint(1, 10) for _ in range(rng.randint(0, 8))]
        k = rng.randint(1, 6)
        kopia = list(tokeny)
        assert najmniejszy_limit(tokeny, k) == wzor(tokeny, k), (tokeny, k)
        assert tokeny == kopia, "lista wejściowa została zmieniona"


def test_brzegowe():
    assert najmniejszy_limit([5, 5, 5], 10) == 5
    assert najmniejszy_limit([1, 1, 1, 100], 2) == 100
    assert najmniejszy_limit([100, 1, 1, 1], 4) == 100
    assert najmniejszy_limit([2, 2, 2, 2, 2], 2) == 6


def miesci_sie(tokeny, k, limit):
    paczki, suma = 1, 0
    for t in tokeny:
        if t > limit:
            return False
        if suma + t > limit:
            paczki, suma = paczki + 1, 0
        suma += t
    return paczki <= k


def test_wydajnosc():
    # S to ok. 10^9: przegląd wszystkich limitów od max do sum albo programowanie dynamiczne O(n² k) się nie zmieszczą.
    rng = random.Random(67)
    tokeny = [rng.randint(1, 100_000) for _ in range(20_000)]
    wynik = w_czasie(lambda: najmniejszy_limit(tokeny, 50), 2.0, "wymagane O(n log S)")
    # Sprawdzenie wyniku bez liczenia go drugi raz: limit musi wystarczać, a o jeden mniejszy już nie.
    assert miesci_sie(tokeny, 50, wynik) and not miesci_sie(tokeny, 50, wynik - 1), wynik
