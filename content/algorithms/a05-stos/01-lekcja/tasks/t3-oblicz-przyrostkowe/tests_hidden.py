"""Testy ukryte: losowe drzewa wyrażeń liczone rekurencyjnie, przypadki brzegowe dzielenia."""
import random

from rozwiazanie import oblicz_przyrostkowe

ZAKRES = 2**31


def podziel(a, b):
    # dzielenie całkowite z obcięciem w stronę zera, liczone dokładnie (bez float)
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def drzewo(rng, rozmiar):
    """Zwraca (tokeny, wartość) albo None, gdy wyszło dzielenie przez zero lub wynik poza zakresem."""
    if rozmiar <= 1:
        x = rng.randint(-30, 30)
        return [str(x)], x
    lewy_rozmiar = rng.randint(1, rozmiar - 1)
    lewe = drzewo(rng, lewy_rozmiar)
    prawe = drzewo(rng, rozmiar - lewy_rozmiar)
    if lewe is None or prawe is None:
        return None
    op = rng.choice("+-*/")
    a, b = lewe[1], prawe[1]
    if op == "/" and b == 0:
        return None
    w = {"+": a + b, "-": a - b, "*": a * b}[op] if op != "/" else podziel(a, b)
    if abs(w) >= ZAKRES:
        return None
    return lewe[0] + prawe[0] + [op], w


def test_losowe():
    rng = random.Random(53)
    sprawdzone = 0
    while sprawdzone < 2000:
        wynik = drzewo(rng, rng.randint(1, 9))
        if wynik is None:
            continue
        tokeny, wartosc = wynik
        assert oblicz_przyrostkowe(list(tokeny)) == wartosc, tokeny
        sprawdzone += 1


def test_dzielenie_w_strone_zera():
    assert oblicz_przyrostkowe(["-7", "2", "/"]) == -3
    assert oblicz_przyrostkowe(["7", "2", "/"]) == 3
    assert oblicz_przyrostkowe(["-7", "-2", "/"]) == 3
    assert oblicz_przyrostkowe(["1", "-3", "/"]) == 0
    assert oblicz_przyrostkowe(["0", "-3", "/"]) == 0
    assert oblicz_przyrostkowe(["-6", "3", "/"]) == -2


def test_kolejnosc_argumentow():
    assert oblicz_przyrostkowe(["2", "10", "-"]) == -8
    assert oblicz_przyrostkowe(["2", "10", "/"]) == 0
    assert oblicz_przyrostkowe(["-12"]) == -12
    assert oblicz_przyrostkowe(["3", "-4", "-"]) == 7
