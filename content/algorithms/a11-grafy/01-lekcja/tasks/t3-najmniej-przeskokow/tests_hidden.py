"""Testy ukryte: losowe grafy porównane z Bellmanem-Fordem (relaksacja krawędzi), wydajność O(V + E)."""
import random

from rozwiazanie import najmniej_przeskokow

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)
from testhelpers import w_czasie


def wzor(polaczenia, start, cel):
    # Odległości poprawiane przez wszystkie krawędzie tak długo, aż nic się nie zmieni.
    if start == cel:
        return 0
    odl = {start: 0}
    zmiana = True
    while zmiana:
        zmiana = False
        for a, b in polaczenia:
            for u, v in ((a, b), (b, a)):
                if u in odl and odl[u] + 1 < odl.get(v, float("inf")):
                    odl[v] = odl[u] + 1
                    zmiana = True
    return odl.get(cel, -1)


def test_losowe():
    rng = random.Random(114)
    for _ in range(800):
        n = rng.randint(2, 10)
        nazwy = [f"u{i}" for i in range(n)]
        polaczenia = [tuple(rng.sample(nazwy, 2)) for _ in range(rng.randint(0, 2 * n))]
        start, cel = rng.choice(nazwy + ["obca"]), rng.choice(nazwy + ["obca"])
        kopia = list(polaczenia)
        assert najmniej_przeskokow(polaczenia, start, cel) == wzor(polaczenia, start, cel), (polaczenia, start, cel)
        assert polaczenia == kopia, "lista połączeń została zmieniona"


def test_krotsza_droga_znaleziona_pozniej():
    # DFS pójdzie najpierw długą drogą a-b-c-d-e-f; najkrótsza a-f ma 1 połączenie.
    polaczenia = [("a", "b"), ("b", "c"), ("c", "d"), ("d", "e"), ("e", "f"), ("a", "f")]
    assert najmniej_przeskokow(polaczenia, "a", "f") == 1
    assert najmniej_przeskokow(polaczenia, "b", "e") == 3
    assert najmniej_przeskokow([("x", "y"), ("x", "y")], "y", "x") == 1


def test_wydajnosc():
    # 100 000 usług, 300 000 losowych połączeń; cel w osobnej części, więc BFS obchodzi wszystko.
    # Odwiedzone trzymane w liście to O(V²).
    rng = random.Random(115)
    n = 100_000
    polaczenia = [(rng.randrange(n), rng.randrange(n)) for _ in range(300_000)]
    polaczenia.append((n, n + 1))
    assert w_czasie(lambda: najmniej_przeskokow(polaczenia, 0, n + 1), 3.0, "wymagane O(V + E)") == -1


def test_wydajnosc_gwiazda():
    # Gwiazda: centrum połączone z 300 000 usług. Po pierwszym kroku kolejka ma 300 000 elementów,
    # więc kolejka na liście z pop(0) przesuwa je za każdym razem: O(V²). Z deque.popleft() to O(V).
    n = 300_000
    polaczenia = [(0, i) for i in range(1, n + 1)] + [("x", "y")]
    assert w_czasie(lambda: najmniej_przeskokow(polaczenia, 0, "y"), 2.0, "wymagane O(V + E), kolejka deque") == -1
    # Ścieżka 0 - 1 - 2 - ... - 99 999: BFS po krawędziach, bez rekurencji.
    sciezka = [(i, i + 1) for i in range(99_999)]
    random.Random(116).shuffle(sciezka)
    assert w_czasie(lambda: najmniej_przeskokow(sciezka, 0, 99_999), 2.0, "wymagane O(V + E)") == 99_999
