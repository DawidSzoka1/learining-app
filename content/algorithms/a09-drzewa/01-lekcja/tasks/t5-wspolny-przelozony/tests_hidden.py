"""Testy ukryte: losowe drzewa porównane z porównaniem dróg od korzenia, brakujące numery, wydajność O(n)."""
import random

from pomocnicze import Wezel, z_poziomow
from rozwiazanie import wspolny_przelozony

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)
from testhelpers import w_czasie


def losowe_drzewo(rng, n):
    """Drzewo o n węzłach z unikalnymi numerami 1..n w losowej kolejności i losowym kształcie."""
    if n == 0:
        return None
    numery = rng.sample(range(1, n + 1), n)
    korzen = Wezel(numery[0])
    wolne = [(korzen, "lewy"), (korzen, "prawy")]
    for x in numery[1:]:
        i = rng.randrange(len(wolne))
        rodzic, strona = wolne[i]
        wolne[i] = wolne[-1]
        wolne.pop()
        nowy = Wezel(x)
        setattr(rodzic, strona, nowy)
        wolne += [(nowy, "lewy"), (nowy, "prawy")]
    return korzen


def droga_do(korzen, x):
    """Lista numerów od korzenia do węzła x albo None (iteracyjnie, ze słownikiem rodziców)."""
    rodzic = {}
    stos = [(korzen, None)] if korzen is not None else []
    while stos:
        w, r = stos.pop()
        rodzic[w.wartosc] = r
        stos += [(d, w.wartosc) for d in (w.lewy, w.prawy) if d is not None]
    if x not in rodzic:
        return None
    droga = []
    while x is not None:
        droga.append(x)
        x = rodzic[x]
    return droga[::-1]


def wzor(korzen, a, b):
    da, db = droga_do(korzen, a), droga_do(korzen, b)
    if da is None or db is None:
        return None
    wspolny = None
    for p, q in zip(da, db):
        if p != q:
            break
        wspolny = p
    return wspolny


def test_losowe():
    rng = random.Random(94)
    for _ in range(800):
        n = rng.randint(0, 15)
        korzen = losowe_drzewo(rng, n)
        a, b = rng.randint(0, n + 1), rng.randint(0, n + 1)  # 0 i n + 1 nie ma w drzewie
        assert wspolny_przelozony(korzen, a, b) == wzor(korzen, a, b), (a, b)


def test_brakujace_numery():
    drzewo = z_poziomow([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4])
    assert wspolny_przelozony(drzewo, 99, 5) is None
    assert wspolny_przelozony(drzewo, 99, 99) is None
    # Przodek jest w drzewie, potomka nie ma: wynik None, a nie numer przodka.
    assert wspolny_przelozony(drzewo, 3, 42) is None
    assert wspolny_przelozony(drzewo, 2, 42) is None


def test_numer_zero_i_przodek():
    drzewo = z_poziomow([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4])
    assert wspolny_przelozony(drzewo, 0, 8) == 1
    assert wspolny_przelozony(drzewo, 0, 1) == 1
    assert wspolny_przelozony(drzewo, 4, 3) == 3
    assert wspolny_przelozony(z_poziomow([0, 1]), 1, 0) == 0


def zygzak(dlugosc, krzak, pierwszy_w_lewo):
    """Ścieżka `dlugosc` węzłów skręcająca na przemian w lewo i w prawo; z drugiej strony każdego węzła
    ścieżki wisi pełne drzewo o `krzak` węzłach. Numery unikalne. Zwraca (korzeń, węzły ścieżki od góry)."""
    sciezka = [Wezel(0) for _ in range(dlugosc)]
    for i, w in enumerate(sciezka):
        dalej = sciezka[i + 1] if i + 1 < dlugosc else None
        krzak_w = z_poziomow([0] * krzak)
        if (i % 2 == 0) == pierwszy_w_lewo:
            w.lewy, w.prawy = dalej, krzak_w
        else:
            w.lewy, w.prawy = krzak_w, dalej
    licznik, stos = 0, [sciezka[0]]
    while stos:
        w = stos.pop()
        licznik += 1
        w.wartosc = licznik
        stos += [d for d in (w.lewy, w.prawy) if d is not None]
    return sciezka[0], sciezka


def test_wydajnosc():
    # Ścieżka 700 węzłów, z boku każdego pełne drzewo z 511 węzłów: n ≈ 360 000, wysokość ok. 700.
    # Szukanie a i b od nowa w poddrzewach na każdym kroku w dół to O(n·h).
    for pierwszy_w_lewo in (True, False):
        korzen, sciezka = zygzak(700, 511, pierwszy_w_lewo)
        krzak = sciezka[690].prawy if sciezka[690].lewy is sciezka[691] else sciezka[690].lewy
        a = krzak.lewy.prawy.wartosc  # węzeł w krzaku przy węźle ścieżki na głębokości 690
        b = sciezka[695].wartosc
        oczekiwane = sciezka[690].wartosc
        assert w_czasie(lambda: wspolny_przelozony(korzen, a, b), 1.5, "wymagane O(n)") == oczekiwane
        assert w_czasie(lambda: wspolny_przelozony(korzen, b, a), 1.5, "wymagane O(n)") == oczekiwane
        assert w_czasie(lambda: wspolny_przelozony(korzen, a, -5), 1.5, "wymagane O(n)") is None
