"""Testy ukryte: losowe drzewa porównane z przejściem iteracyjnym, drzewo-lista, głębokie drzewo."""
import random

from pomocnicze import Wezel, z_poziomow
from rozwiazanie import liczba_poziomow

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)


def losowe_drzewo(rng, n):
    """Drzewo o n węzłach: każdy nowy węzeł trafia w losowe wolne miejsce (lewe albo prawe dziecko)."""
    if n == 0:
        return None
    korzen = Wezel(rng.randint(-3, 3))
    wolne = [(korzen, "lewy"), (korzen, "prawy")]
    for _ in range(n - 1):
        i = rng.randrange(len(wolne))
        rodzic, strona = wolne[i]
        wolne[i] = wolne[-1]
        wolne.pop()
        nowy = Wezel(rng.randint(-3, 3))
        setattr(rodzic, strona, nowy)
        wolne += [(nowy, "lewy"), (nowy, "prawy")]
    return korzen


def wzor(korzen):
    # Stos par (węzeł, głębokość); wynik to największa głębokość.
    najwiecej = 0
    stos = [(korzen, 1)] if korzen is not None else []
    while stos:
        wezel, g = stos.pop()
        najwiecej = max(najwiecej, g)
        for dziecko in (wezel.lewy, wezel.prawy):
            if dziecko is not None:
                stos.append((dziecko, g + 1))
    return najwiecej


def test_losowe():
    rng = random.Random(90)
    for _ in range(500):
        korzen = losowe_drzewo(rng, rng.randint(0, 25))
        assert liczba_poziomow(korzen) == wzor(korzen)


def test_drzewo_jak_lista():
    # Same prawe dzieci: 1 → 2 → 3 → 4 → 5.
    korzen = None
    for w in range(5, 0, -1):
        korzen = Wezel(w, None, korzen)
    assert liczba_poziomow(korzen) == 5
    # Zygzak: lewe, prawe, lewe...
    assert liczba_poziomow(z_poziomow([1, 2, None, None, 3, 4])) == 4


def test_wartosci_zero_i_ujemne():
    assert liczba_poziomow(z_poziomow([0, 0, None, 0])) == 3
    assert liczba_poziomow(z_poziomow([-1, None, -2])) == 2


def test_duze_drzewo():
    # Ścieżka 600 węzłów w lewo, a z każdego węzła ścieżki w prawo pełne drzewo z 31 węzłów (5 poziomów).
    korzen = None
    for _ in range(600):
        korzen = Wezel(1, korzen, z_poziomow(list(range(31))))
    assert liczba_poziomow(korzen) == 600 + 5
