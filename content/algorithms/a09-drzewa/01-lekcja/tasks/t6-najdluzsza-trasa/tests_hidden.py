"""Testy ukryte: losowe drzewa porównane z BFS z każdego węzła, trasy omijające korzeń, wydajność O(n)."""
import random
from collections import deque

from pomocnicze import Wezel, z_poziomow
from rozwiazanie import najdluzsza_trasa

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)
from testhelpers import w_czasie


def losowe_drzewo(rng, n, sciezka=False):
    """Drzewo o n węzłach: każdy nowy węzeł trafia w losowe wolne miejsce (albo pod ostatni węzeł)."""
    if n == 0:
        return None
    korzen = Wezel(0)
    wolne = [(korzen, "lewy"), (korzen, "prawy")]
    for _ in range(n - 1):
        i = len(wolne) - rng.randint(1, 2) if sciezka else rng.randrange(len(wolne))
        rodzic, strona = wolne[i]
        wolne[i] = wolne[-1]
        wolne.pop()
        nowy = Wezel(0)
        setattr(rodzic, strona, nowy)
        wolne += [(nowy, "lewy"), (nowy, "prawy")]
    return korzen


def sasiedzi(korzen):
    graf = {}
    stos = [korzen] if korzen is not None else []
    while stos:
        w = stos.pop()
        graf.setdefault(id(w), [])
        for d in (w.lewy, w.prawy):
            if d is not None:
                graf[id(w)].append(id(d))
                graf.setdefault(id(d), []).append(id(w))
                stos.append(d)
    return graf


def odleglosci(graf, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in graf[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def wzor(korzen):
    # Drzewo jako graf nieskierowany, BFS z każdego węzła: największa odległość w kablach.
    graf = sasiedzi(korzen)
    return max((max(odleglosci(graf, s).values()) for s in graf), default=0)


def test_losowe():
    rng = random.Random(95)
    for _ in range(400):
        korzen = losowe_drzewo(rng, rng.randint(0, 25), sciezka=rng.random() < 0.2)
        assert najdluzsza_trasa(korzen) == wzor(korzen)


def test_trasa_omija_korzen():
    # Korzeń ma tylko lewe dziecko, a najdłuższa trasa (6 kabli) leży cała w lewym poddrzewie.
    drzewo = z_poziomow([1, 2, None, 3, 4, 5, None, None, 6, 7, None, None, 8])
    assert najdluzsza_trasa(drzewo) == 6
    assert najdluzsza_trasa(drzewo) == wzor(drzewo)


def test_wydajnosc():
    # Ścieżka 700 węzłów w lewo, z każdego w prawo pełne drzewo z 511 węzłów: n ≈ 360 000, wysokość ok. 700.
    # Liczenie wysokości poddrzewa od nowa w każdym węźle to O(n·h).
    korzen = None
    for _ in range(700):
        korzen = Wezel(0, korzen, z_poziomow([0] * 511))
    # Trasa: najgłębszy liść krzaka przy korzeniu (9 kabli w dół od korzenia) w górę do korzenia,
    # potem w dół ścieżką do jej końca (699 kabli) i w dół do liścia ostatniego krzaka (9 kabli).
    assert w_czasie(lambda: najdluzsza_trasa(korzen), 1.5, "wymagane O(n)") == 9 + 699 + 9
