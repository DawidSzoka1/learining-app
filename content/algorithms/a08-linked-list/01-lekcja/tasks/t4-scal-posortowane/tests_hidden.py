"""Testy ukryte: porównanie z sorted, użycie istniejących węzłów, czas O(n + m), pamięć O(1)."""
import random

from pomocnicze import do_listy, z_listy
from rozwiazanie import scal_posortowane
from testhelpers import szczyt_pamieci, w_czasie


def wezly(glowa):
    wynik = []
    while glowa is not None:
        wynik.append(glowa)
        glowa = glowa.nastepny
    return wynik


def test_losowe():
    rng = random.Random(83)
    for _ in range(2000):
        a = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 8)))
        b = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 8)))
        la, lb = z_listy(a), z_listy(b)
        stare = {id(w) for w in wezly(la) + wezly(lb)}
        wynik = scal_posortowane(la, lb)
        nowe = wezly(wynik)
        assert [w.wartosc for w in nowe] == sorted(a + b), (a, b)
        assert len(nowe) == len(stare) and {id(w) for w in nowe} == stare, "wynik ma składać się z węzłów wejścia"


def test_wydajnosc():
    n = 200_000
    a = z_listy(list(range(0, 2 * n, 2)))
    b = z_listy(list(range(1, 2 * n, 2)))
    wynik = w_czasie(lambda: scal_posortowane(a, b), 1.0, "wymagane O(n + m)")
    assert do_listy(wynik) == list(range(2 * n))
    a = z_listy(list(range(0, 100_000, 2)))
    b = z_listy(list(range(1, 100_000, 2)))
    wynik, szczyt = szczyt_pamieci(lambda: scal_posortowane(a, b))
    assert szczyt < 50_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1) (bez listy wartości i nowych węzłów)"
    assert wynik.wartosc == 0 and wynik.nastepny.wartosc == 1
