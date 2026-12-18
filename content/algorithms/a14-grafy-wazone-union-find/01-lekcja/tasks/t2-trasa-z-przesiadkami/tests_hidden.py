"""Testy ukryte: porównanie z przeglądem wszystkich tras o dozwolonej długości, wydajność O(k · E)."""
import random

from rozwiazanie import najtansza_trasa
from testhelpers import w_czasie


def wzor(n, loty, start, cel, k):
    # Przegląd wszystkich ciągów najwyżej k + 1 lotów zaczynających się w start.
    wychodzace = [[] for _ in range(n)]
    for a, b, c in loty:
        wychodzace[a].append((b, c))
    najlepsza = [float("inf")]

    def idz(u, koszt, zostalo):
        if u == cel:
            najlepsza[0] = min(najlepsza[0], koszt)
        if zostalo == 0:
            return
        for v, c in wychodzace[u]:
            idz(v, koszt + c, zostalo - 1)

    idz(start, 0, k + 1)
    return -1 if najlepsza[0] == float("inf") else najlepsza[0]


def test_losowe():
    rng = random.Random(1404)
    for _ in range(600):
        n = rng.randint(2, 6)
        loty = []
        for _ in range(rng.randint(0, 10)):
            a, b = rng.sample(range(n), 2)
            loty.append((a, b, rng.randint(1, 20)))
        start, cel = rng.randrange(n), rng.randrange(n)
        k = rng.randint(0, 4)
        kopia = list(loty)
        assert najtansza_trasa(n, loty, start, cel, k) == wzor(n, loty, start, cel, k), (n, loty, start, cel, k)
        assert loty == kopia, "lista lotów została zmieniona"


def test_runda_nie_moze_uzyc_wlasnych_wynikow():
    # Loty podane w kolejności „wzdłuż trasy”: aktualizacja w miejscu zrobiłaby w jednej rundzie całą trasę.
    loty = [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 3, 50)]
    assert najtansza_trasa(4, loty, 0, 3, 0) == 50
    assert najtansza_trasa(4, loty, 0, 3, 1) == 50
    assert najtansza_trasa(4, loty, 0, 3, 2) == 3


def test_tansza_droga_z_wieksza_liczba_przesiadek():
    # Do lotniska 2 taniej jest przez 1 (koszt 2, jedna przesiadka), ale wtedy brakuje przesiadek do celu.
    loty = [(0, 1, 1), (1, 2, 1), (0, 2, 5), (2, 3, 1)]
    assert najtansza_trasa(4, loty, 0, 3, 1) == 6
    assert najtansza_trasa(4, loty, 0, 3, 2) == 3
    assert najtansza_trasa(4, loty, 0, 3, 0) == -1


def test_cykl_i_duzy_limit():
    loty = [(0, 1, 2), (1, 0, 2), (1, 2, 2)]
    assert najtansza_trasa(3, loty, 0, 2, 1) == 4
    assert najtansza_trasa(3, loty, 0, 2, 50) == 4


def test_wydajnosc():
    rng = random.Random(1405)
    # Gęsty mały graf: tras o 9 lotach jest tu ponad sto milionów, a rund relaksacji tylko 9.
    n = 9
    geste = [(a, b, rng.randint(1, 100)) for a in range(n) for b in range(n) if a != b]
    w_czasie(lambda: najtansza_trasa(n, geste, 0, 8, 8), 1.0, "przegląd wszystkich tras jest wykładniczy")
    n = 1000
    loty = []
    for _ in range(20_000):
        a, b = rng.sample(range(n), 2)
        loty.append((a, b, rng.randint(1, 1000)))
    wynik = w_czasie(lambda: najtansza_trasa(n, loty, 0, n - 1, 50), 4.0, "wymagane O(k · E)")
    assert wynik > 0
