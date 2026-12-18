"""Testy ukryte: losowe mapy porównane z łączeniem pól (union-find), wejście bez zmian, wydajność."""
import random

from rozwiazanie import najwiekszy_obszar

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)
from testhelpers import w_czasie


def wzor(mapa):
    # Union-find po polach z jedynką: łączy każde pole z prawym i dolnym sąsiadem.
    rodzic = {}

    def znajdz(x):
        while rodzic[x] != x:
            rodzic[x] = rodzic[rodzic[x]]
            x = rodzic[x]
        return x

    for w, wiersz in enumerate(mapa):
        for k, v in enumerate(wiersz):
            if v == 1:
                rodzic[(w, k)] = (w, k)
    for w, k in list(rodzic):
        for sasiad in ((w + 1, k), (w, k + 1)):
            if sasiad in rodzic:
                rodzic[znajdz((w, k))] = znajdz(sasiad)
    rozmiary = {}
    for pole in rodzic:
        r = znajdz(pole)
        rozmiary[r] = rozmiary.get(r, 0) + 1
    return max(rozmiary.values(), default=0)


def test_losowe():
    rng = random.Random(112)
    for _ in range(600):
        w, k = rng.randint(1, 7), rng.randint(1, 7)
        p = rng.random()
        mapa = [[1 if rng.random() < p else 0 for _ in range(k)] for _ in range(w)]
        kopia = [list(r) for r in mapa]
        assert najwiekszy_obszar(mapa) == wzor(mapa), mapa
        assert mapa == kopia, "mapa została zmieniona"


def test_ksztalty():
    # Spirala: jeden obszar, który zawija się do środka.
    spirala = [[1, 1, 1, 1, 1],
               [0, 0, 0, 0, 1],
               [1, 1, 1, 0, 1],
               [1, 0, 0, 0, 1],
               [1, 1, 1, 1, 1]]
    assert najwiekszy_obszar(spirala) == 17
    # Szachownica: pola po skosie się nie łączą.
    szachownica = [[(w + k) % 2 for k in range(6)] for w in range(6)]
    assert najwiekszy_obszar(szachownica) == 1
    assert najwiekszy_obszar([[1], [1], [0], [1]]) == 2
    assert najwiekszy_obszar([[]]) == 0


def test_wydajnosc():
    # Mapa 1000 × 1000 z losowymi polami (45% jedynek, obszary małe, więc rekurencja też się zmieści).
    rng = random.Random(113)
    mapa = [[1 if rng.random() < 0.45 else 0 for _ in range(1000)] for _ in range(1000)]
    oczekiwane = wzor(mapa)
    assert w_czasie(lambda: najwiekszy_obszar(mapa), 4.0, "wymagane O(wiersze × kolumny)") == oczekiwane
