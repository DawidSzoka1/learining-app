"""Testy ukryte: losowe drzewa porównane z odtwarzaniem dróg przez rodziców, drzewo-lista."""
import random

from pomocnicze import Wezel, z_poziomow
from rozwiazanie import sciezki_decyzji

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
    # Najpierw słownik dziecko → rodzic i liście w kolejności od lewej do prawej,
    # potem każda droga odtworzona od liścia w górę i odwrócona.
    if korzen is None:
        return []
    rodzic = {id(korzen): None}
    liscie = []
    stos = [korzen]
    while stos:
        w = stos.pop()
        if w.lewy is None and w.prawy is None:
            liscie.append(w)
        for d in (w.prawy, w.lewy):
            if d is not None:
                rodzic[id(d)] = w
                stos.append(d)
    drogi = []
    for lisc in liscie:
        droga = []
        w = lisc
        while w is not None:
            droga.append(w.wartosc)
            w = rodzic[id(w)]
        drogi.append(droga[::-1])
    return drogi


def test_losowe():
    rng = random.Random(92)
    for _ in range(500):
        korzen = losowe_drzewo(rng, rng.randint(0, 20))
        assert sciezki_decyzji(korzen) == wzor(korzen)


def test_brzegowe():
    assert sciezki_decyzji(None) == []
    # Węzeł z jednym dzieckiem nie jest liściem: droga [1] nie może się pojawić.
    assert sciezki_decyzji(z_poziomow([1, None, 2])) == [[1, 2]]
    assert sciezki_decyzji(z_poziomow([0, 0, None, 0, 0])) == [[0, 0, 0], [0, 0, 0]]


def test_wynik_to_niezalezne_listy():
    wynik = sciezki_decyzji(z_poziomow([1, 2, 3, 4, 5]))
    assert wynik == [[1, 2, 4], [1, 2, 5], [1, 3]]
    wynik[0].append(99)
    assert wynik[1] == [1, 2, 5], "drogi w wyniku nie mogą być tą samą listą"


def test_dlugie_drogi():
    # Ścieżka 500 węzłów w lewo, każdy węzeł ścieżki ma prawe dziecko-liść: 501 dróg.
    korzen = Wezel(500)
    for w in range(499, -1, -1):
        korzen = Wezel(w, korzen, Wezel(-w))
    wynik = sciezki_decyzji(korzen)
    assert wynik == wzor(korzen)
    assert len(wynik) == 501 and len(wynik[0]) == 501
