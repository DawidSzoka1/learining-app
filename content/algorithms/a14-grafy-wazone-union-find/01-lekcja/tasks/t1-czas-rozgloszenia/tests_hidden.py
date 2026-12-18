"""Testy ukryte: porównanie z algorytmem Floyda-Warshalla, wydajność O((V + E) log V)."""
import random

from rozwiazanie import czas_rozgloszenia
from testhelpers import w_czasie

NIESK = float("inf")


def wzor(n, lacza, zrodlo):
    # Najkrótsze drogi między wszystkimi parami w O(n^3): zupełnie inna metoda niż Dijkstra.
    d = [[NIESK] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for a, b, w in lacza:
        d[a][b] = min(d[a][b], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    najdalej = max(d[zrodlo])
    return -1 if najdalej == NIESK else najdalej


def losowy(rng, n, m, max_w):
    return [(rng.randrange(n), rng.randrange(n), rng.randint(0, max_w)) for _ in range(m)]


def test_losowe():
    rng = random.Random(1401)
    for _ in range(500):
        n = rng.randint(1, 8)
        lacza = losowy(rng, n, rng.randint(0, 20), 9)
        zrodlo = rng.randrange(n)
        kopia = list(lacza)
        assert czas_rozgloszenia(n, lacza, zrodlo) == wzor(n, lacza, zrodlo), (n, lacza, zrodlo)
        assert lacza == kopia, "lista łączy została zmieniona"


def test_geste_grafy():
    rng = random.Random(1402)
    for _ in range(60):
        n = rng.randint(5, 12)
        lacza = losowy(rng, n, 5 * n, 30)
        zrodlo = rng.randrange(n)
        assert czas_rozgloszenia(n, lacza, zrodlo) == wzor(n, lacza, zrodlo), (n, lacza, zrodlo)


def test_kierunek_i_petle():
    assert czas_rozgloszenia(3, [(1, 0, 1), (2, 1, 1)], 0) == -1
    assert czas_rozgloszenia(3, [(1, 0, 1), (2, 1, 1)], 2) == 2
    assert czas_rozgloszenia(2, [(0, 0, 5), (0, 1, 2)], 0) == 2
    assert czas_rozgloszenia(3, [(0, 1, 1), (1, 0, 1), (1, 2, 1)], 0) == 2


def test_wydajnosc():
    rng = random.Random(1403)
    n = 20_000
    # Łańcuch w losowej kolejności gwarantuje, że wszystko jest osiągalne, plus losowe skróty.
    kolejnosc = list(range(1, n))
    rng.shuffle(kolejnosc)
    kolejnosc = [0] + kolejnosc
    lacza = [(kolejnosc[i], kolejnosc[i + 1], rng.randint(1, 1000)) for i in range(n - 1)]
    lacza += [(rng.randrange(n), rng.randrange(n), rng.randint(1, 1000)) for _ in range(100_000)]
    rng.shuffle(lacza)
    wynik = w_czasie(lambda: czas_rozgloszenia(n, lacza, 0), 3.0, "wymagane O((V + E) log V), czyli kopiec")
    assert wynik > 0
