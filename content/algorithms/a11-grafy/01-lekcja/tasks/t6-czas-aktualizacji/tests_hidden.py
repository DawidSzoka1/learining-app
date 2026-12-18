"""Testy ukryte: porównanie z symulacją minuta po minucie, wejście bez zmian, wydajność."""
import random

from rozwiazanie import czas_aktualizacji

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)
from testhelpers import w_czasie


def wzor(siatka):
    s = [list(r) for r in siatka]
    minuty = 0
    while True:
        do_zmiany = [
            (w, k)
            for w in range(len(s))
            for k in range(len(s[w]))
            if s[w][k] == 1
            and any(
                0 <= w + dw < len(s) and 0 <= k + dk < len(s[w]) and s[w + dw][k + dk] == 2
                for dw, dk in ((1, 0), (-1, 0), (0, 1), (0, -1))
            )
        ]
        if not do_zmiany:
            break
        for w, k in do_zmiany:
            s[w][k] = 2
        minuty += 1
    return -1 if any(1 in r for r in s) else minuty


def test_losowe():
    rng = random.Random(120)
    for _ in range(800):
        w, k = rng.randint(1, 6), rng.randint(1, 6)
        siatka = [[rng.choice((0, 1, 1, 1, 2)) for _ in range(k)] for _ in range(w)]
        kopia = [list(r) for r in siatka]
        assert czas_aktualizacji(siatka) == wzor(siatka), siatka
        assert siatka == kopia, "siatka została zmieniona"


def test_brzegowe():
    assert czas_aktualizacji([[2, 2], [2, 2]]) == 0
    assert czas_aktualizacji([[0]]) == 0
    assert czas_aktualizacji([[1, 0, 2]]) == -1
    # Dwa źródła naraz: środek dostaje aktualizację po 2 minutach z obu stron, a nie po 4 z jednej.
    assert czas_aktualizacji([[2, 1, 1, 1, 1, 2]]) == 2
    assert czas_aktualizacji([[2], [1], [1], [1]]) == 3


def test_wydajnosc():
    # 600 × 600 serwerów ze starą wersją i jeden nowy w rogu: aktualizacja trwa 1198 minut.
    # Symulacja minuta po minucie przegląda całą siatkę 1198 razy.
    n = 600
    siatka = [[1] * n for _ in range(n)]
    siatka[0][0] = 2
    assert w_czasie(lambda: czas_aktualizacji(siatka), 3.0, "wymagane O(wiersze × kolumny)") == 2 * (n - 1)
    siatka[n - 1][n - 1] = 0
    siatka[n - 1][n - 2] = 0
    siatka[n - 2][n - 1] = 0
    siatka[n - 2][n - 2] = 0
    siatka[n - 1][n - 1] = 1  # serwer w rogu odcięty od reszty
    assert w_czasie(lambda: czas_aktualizacji(siatka), 3.0, "wymagane O(wiersze × kolumny)") == -1
