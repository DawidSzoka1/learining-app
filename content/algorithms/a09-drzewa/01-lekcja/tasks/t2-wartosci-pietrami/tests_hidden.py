"""Testy ukryte: losowe drzewa porównane z DFS zapisującym głębokość, wydajność O(n)."""
import random

from pomocnicze import Wezel, z_poziomow
from rozwiazanie import wartosci_pietrami

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)
from testhelpers import w_czasie


def losowe_drzewo(rng, n):
    """Drzewo o n węzłach: każdy nowy węzeł trafia w losowe wolne miejsce (lewe albo prawe dziecko)."""
    if n == 0:
        return None
    korzen = Wezel(rng.randint(-5, 5))
    wolne = [(korzen, "lewy"), (korzen, "prawy")]
    for _ in range(n - 1):
        i = rng.randrange(len(wolne))
        rodzic, strona = wolne[i]
        wolne[i] = wolne[-1]
        wolne.pop()
        nowy = Wezel(rng.randint(-5, 5))
        setattr(rodzic, strona, nowy)
        wolne += [(nowy, "lewy"), (nowy, "prawy")]
    return korzen


def wzor(korzen):
    # DFS preorder (najpierw lewe) dopisuje wartość do listy swojej głębokości:
    # w obrębie jednej głębokości węzły pojawiają się od lewej do prawej.
    wynik = []
    stos = [(korzen, 0)] if korzen is not None else []
    while stos:
        wezel, g = stos.pop()
        if g == len(wynik):
            wynik.append([])
        wynik[g].append(wezel.wartosc)
        for dziecko in (wezel.prawy, wezel.lewy):
            if dziecko is not None:
                stos.append((dziecko, g + 1))
    return wynik


def test_losowe():
    rng = random.Random(91)
    for _ in range(500):
        korzen = losowe_drzewo(rng, rng.randint(0, 25))
        assert wartosci_pietrami(korzen) == wzor(korzen)


def test_brzegowe():
    assert wartosci_pietrami(None) == []
    assert wartosci_pietrami(z_poziomow([1, 2, None, 3, None, 4])) == [[1], [2], [3], [4]]
    # Dziura w środku piętra: wartości z obu stron zostają w jednej liście.
    assert wartosci_pietrami(z_poziomow([1, 2, 3, None, 4, 5, None])) == [[1], [2, 3], [4, 5]]


def test_wydajnosc_szerokie():
    # Pełne drzewo 2^19 - 1 węzłów: ostatnie piętro ma 262 144 węzły (lista.pop(0) byłaby tu bardzo wolna).
    n = 2**19 - 1
    korzen = z_poziomow(list(range(n)))
    wynik = w_czasie(lambda: wartosci_pietrami(korzen), 1.0, "wymagane O(n), kolejka deque")
    assert len(wynik) == 19 and wynik[-1][0] == 2**18 - 1 and wynik[-1][-1] == n - 1


def test_wydajnosc_glebokie():
    # Ścieżka 700 węzłów w lewo, z każdego węzła w prawo pełne drzewo z 511 węzłów: n ≈ 360 000, 709 pięter.
    # Osobne przejście całego drzewa dla każdego piętra (O(n·h)) jest tu wielokrotnie za wolne.
    korzen = None
    for _ in range(700):
        korzen = Wezel(0, korzen, z_poziomow(list(range(511))))
    oczekiwane = wzor(korzen)
    assert w_czasie(lambda: wartosci_pietrami(korzen), 1.5, "wymagane O(n)") == oczekiwane
