"""Testy ukryte: porównanie z algorytmem Kruskala na wszystkich parach, wydajność O(n^2)."""
import random

from rozwiazanie import min_dlugosc_kabla
from testhelpers import w_czasie


def wzor(punkty):
    # Kruskal z prostą tablicą etykiet grup: inna metoda niż Prim z rozwiązania wzorcowego.
    n = len(punkty)
    krawedzie = sorted(
        (abs(punkty[i][0] - punkty[j][0]) + abs(punkty[i][1] - punkty[j][1]), i, j)
        for i in range(n)
        for j in range(i + 1, n)
    )
    grupa = list(range(n))
    suma = 0
    for d, i, j in krawedzie:
        if grupa[i] != grupa[j]:
            stara, nowa = grupa[j], grupa[i]
            grupa = [nowa if g == stara else g for g in grupa]
            suma += d
    return suma


def losowe_punkty(rng, n, zakres):
    punkty = set()
    while len(punkty) < n:
        punkty.add((rng.randint(-zakres, zakres), rng.randint(-zakres, zakres)))
    punkty = list(punkty)
    rng.shuffle(punkty)
    return punkty


def test_losowe():
    rng = random.Random(1413)
    for _ in range(300):
        punkty = losowe_punkty(rng, rng.randint(1, 9), 8)
        kopia = list(punkty)
        assert min_dlugosc_kabla(punkty) == wzor(punkty), punkty
        assert punkty == kopia, "lista punktów została zmieniona"


def test_wieksze_losowe():
    rng = random.Random(1414)
    for _ in range(15):
        punkty = losowe_punkty(rng, rng.randint(40, 80), 50)
        assert min_dlugosc_kabla(punkty) == wzor(punkty)


def test_wydajnosc():
    rng = random.Random(1415)
    punkty = losowe_punkty(rng, 800, 10**6)
    wynik = w_czasie(lambda: min_dlugosc_kabla(punkty), 2.0, "wymagane O(n^2) albo O(n^2 log n)")
    assert wynik > 0
