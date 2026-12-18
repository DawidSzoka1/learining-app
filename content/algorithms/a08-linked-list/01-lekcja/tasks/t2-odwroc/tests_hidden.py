"""Testy ukryte: losowe listy, te same obiekty węzłów, czas O(n), pamięć O(1)."""
import random

from pomocnicze import do_listy, z_listy
from rozwiazanie import odwroc
from testhelpers import szczyt_pamieci, w_czasie


def wezly(glowa):
    wynik = []
    while glowa is not None:
        wynik.append(glowa)
        glowa = glowa.nastepny
    return wynik


def test_losowe():
    rng = random.Random(81)
    for _ in range(2000):
        wartosci = [rng.randint(-5, 5) for _ in range(rng.randint(0, 12))]
        glowa = z_listy(wartosci)
        przed = wezly(glowa)
        nowa = odwroc(glowa)
        po = wezly(nowa)
        assert [w.wartosc for w in po] == wartosci[::-1], wartosci
        assert len(po) == len(przed) and all(a is b for a, b in zip(po, reversed(przed))), "utworzono nowe węzły"


def test_podwojne_odwrocenie():
    glowa = z_listy([1, 2, 3])
    assert do_listy(odwroc(odwroc(glowa))) == [1, 2, 3]


def test_wydajnosc():
    n = 300_000
    glowa = z_listy(list(range(n)))
    nowa = w_czasie(lambda: odwroc(glowa), 1.0, "wymagane O(n)")
    assert nowa.wartosc == n - 1
    # pamięć: bez listy węzłów i bez rekurencji (która przy długiej liście i tak by się wyłożyła)
    glowa = z_listy(list(range(100_000)))
    nowa, szczyt = szczyt_pamieci(lambda: odwroc(glowa))
    assert szczyt < 50_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1)"
    assert nowa.wartosc == 99_999 and nowa.nastepny.wartosc == 99_998
