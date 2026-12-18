"""Testy ukryte: losowe grafy porównane z łączeniem zbiorów (union-find), wydajność O(V + E)."""
import random

from rozwiazanie import czy_sie_widza

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)
from testhelpers import w_czasie


def wzor(polaczenia, start, cel):
    # Union-find: dwa serwery się widzą, gdy po połączeniu wszystkich par mają ten sam reprezentant.
    rodzic = {}

    def znajdz(x):
        rodzic.setdefault(x, x)
        while rodzic[x] != x:
            x = rodzic[x]
        return x

    for a, b in polaczenia:
        rodzic[znajdz(a)] = znajdz(b)
    return start == cel or znajdz(start) == znajdz(cel)


def test_losowe():
    rng = random.Random(110)
    for _ in range(800):
        n = rng.randint(1, 9)
        nazwy = [f"s{i}" for i in range(n)]
        polaczenia = [tuple(rng.sample(nazwy, 2)) for _ in range(rng.randint(0, n + 2)) if n >= 2]
        start, cel = rng.choice(nazwy + ["obcy"]), rng.choice(nazwy + ["obcy"])
        kopia = list(polaczenia)
        assert czy_sie_widza(polaczenia, start, cel) is wzor(polaczenia, start, cel), (polaczenia, start, cel)
        assert polaczenia == kopia, "lista połączeń została zmieniona"


def test_brzegowe():
    assert czy_sie_widza([("a", "b"), ("a", "b"), ("b", "a")], "b", "a") is True
    assert czy_sie_widza([("a", "b")], "a", "z") is False
    assert czy_sie_widza([("a", "b")], "z", "a") is False
    assert czy_sie_widza([], "z", "z") is True
    # Numery zamiast nazw też są poprawnymi nazwami serwerów; 0 to zwykły serwer.
    assert czy_sie_widza([(0, 1), (1, 2)], 0, 2) is True


def test_wydajnosc():
    # Losowe drzewo 200 000 serwerów (płytkie, więc rekurencyjny DFS też się zmieści) plus osobna para.
    # Cel jest poza drzewem, więc trzeba obejść całe drzewo. Odwiedzone trzymane w liście to O(V²).
    rng = random.Random(111)
    n = 200_000
    polaczenia = [(rng.randrange(i), i) for i in range(1, n)]
    rng.shuffle(polaczenia)
    polaczenia.append(("x", "y"))
    assert w_czasie(lambda: czy_sie_widza(polaczenia, 0, "y"), 2.0, "wymagane O(V + E)") is False
    assert w_czasie(lambda: czy_sie_widza(polaczenia, 0, n - 1), 2.0, "wymagane O(V + E)") is True
