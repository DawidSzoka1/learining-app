"""Testy ukryte: porównanie z symulacją, która liczy przyjęte żądania od zera, wydajność O(n)."""
import random

from rozwiazanie import filtruj_zadania
from testhelpers import w_czasie


def wzor(czasy, limit, okno):
    przyjete = []
    wynik = []
    for t in czasy:
        w_oknie = sum(1 for p in przyjete if t - okno < p <= t)
        ok = w_oknie < limit
        if ok:
            przyjete.append(t)
        wynik.append(ok)
    return wynik


def test_losowe():
    rng = random.Random(74)
    for _ in range(3000):
        czasy = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 12)))
        limit = rng.randint(1, 4)
        okno = rng.randint(1, 8)
        assert filtruj_zadania(czasy, limit, okno) == wzor(czasy, limit, okno), (czasy, limit, okno)


def test_granica_okna():
    # żądanie sprzed dokładnie `okno` sekund już się nie liczy: przedział (t - okno, t]
    assert filtruj_zadania([0, 10], 1, 10) == [True, True]
    assert filtruj_zadania([0, 9], 1, 10) == [True, False]
    # odrzucone żądanie nie przedłuża blokady
    assert filtruj_zadania([0, 5, 10, 11], 1, 10) == [True, False, True, False]


def test_wydajnosc():
    # 600 tys. żądań, limit 200 tys.: w oknie stale jest 200 tys. przyjętych żądań.
    # Liczenie ich od zera albo usuwanie z początku zwykłej listy (pop(0)) jest za wolne.
    n = 600_000
    czasy = list(range(n))
    w = w_czasie(lambda: filtruj_zadania(czasy, 200_000, 200_000), 1.5, "wymagane O(n)")
    assert w == [True] * n
    gesto = [t // 4 for t in range(n)]  # po 4 żądania na sekundę, przyjmowane są 2 pierwsze w każdej sekundzie
    w = w_czasie(lambda: filtruj_zadania(gesto, 2, 1), 1.5, "wymagane O(n)")
    assert w == [i % 4 < 2 for i in range(n)]
