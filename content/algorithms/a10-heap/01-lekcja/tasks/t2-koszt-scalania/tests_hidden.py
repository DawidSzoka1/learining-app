"""Testy ukryte: porównanie z przeglądem wszystkich kolejności scalania, wydajność O(n log n)."""
import random
from functools import lru_cache

from rozwiazanie import koszt_scalania
from testhelpers import w_czasie


def wzor(rozmiary):
    # Pełny przegląd: dla każdego stanu (posortowana krotka rozmiarów) próbuje scalić każdą parę.
    @lru_cache(maxsize=None)
    def najtaniej(stan):
        if len(stan) <= 1:
            return 0
        best = None
        for i in range(len(stan)):
            for j in range(i + 1, len(stan)):
                s = stan[i] + stan[j]
                reszta = stan[:i] + stan[i + 1 : j] + stan[j + 1 :] + (s,)
                koszt = s + najtaniej(tuple(sorted(reszta)))
                if best is None or koszt < best:
                    best = koszt
        return best

    return najtaniej(tuple(sorted(rozmiary)))


def test_losowe():
    rng = random.Random(102)
    for _ in range(300):
        rozmiary = [rng.randint(1, 30) for _ in range(rng.randint(0, 7))]
        kopia = list(rozmiary)
        assert koszt_scalania(rozmiary) == wzor(rozmiary), rozmiary
        assert rozmiary == kopia, "lista rozmiarów została zmieniona"


def test_nie_tylko_kolejno():
    # Scalanie po kolei od lewej (1+2, 3+3, 6+4...) nie jest optymalne, gdy duże segmenty stoją na początku.
    assert koszt_scalania([100, 1, 1, 1]) == 2 + 3 + 103
    assert koszt_scalania([5, 5, 5, 5]) == 10 + 10 + 20


def test_wydajnosc():
    rng = random.Random(103)
    rozmiary = [rng.randint(1, 10**6) for _ in range(200_000)]
    w_czasie(lambda: koszt_scalania(rozmiary), 2.0, "wymagane O(n log n)")
