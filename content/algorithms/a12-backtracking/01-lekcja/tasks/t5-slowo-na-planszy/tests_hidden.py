"""Testy ukryte: porównanie z przeszukiwaniem wszerz po stanach (pole, użyte pola), plansza bez zmian."""
import random
from collections import deque

from rozwiazanie import slowo_na_planszy


def wzor(plansza, slowo):
    # BFS po stanach (pole, zbiór użytych pól, ile liter już ułożono). Inny sposób niż DFS z cofaniem.
    if not slowo:
        return True
    w_max, k_max = len(plansza), len(plansza[0]) if plansza else 0
    kolejka = deque(
        ((w, k), frozenset([(w, k)]), 1) for w in range(w_max) for k in range(k_max) if plansza[w][k] == slowo[0]
    )
    while kolejka:
        (w, k), uzyte, ile = kolejka.popleft()
        if ile == len(slowo):
            return True
        for nw, nk in ((w + 1, k), (w - 1, k), (w, k + 1), (w, k - 1)):
            if 0 <= nw < w_max and 0 <= nk < k_max and (nw, nk) not in uzyte and plansza[nw][nk] == slowo[ile]:
                kolejka.append(((nw, nk), uzyte | {(nw, nk)}, ile + 1))
    return False


def test_losowe():
    rng = random.Random(123)
    trafien = 0
    for _ in range(800):
        w, k = rng.randint(1, 4), rng.randint(1, 4)
        litery = "AB" if rng.random() < 0.5 else "ABC"
        plansza = ["".join(rng.choice(litery) for _ in range(k)) for _ in range(w)]
        slowo = "".join(rng.choice(litery) for _ in range(rng.randint(1, 7)))
        kopia = list(plansza)
        oczekiwane = wzor(plansza, slowo)
        trafien += oczekiwane
        assert slowo_na_planszy(plansza, slowo) is oczekiwane, (plansza, slowo)
        assert plansza == kopia, "plansza została zmieniona"
    assert 150 < trafien < 650


def test_pole_tylko_raz():
    assert slowo_na_planszy(["AB"], "ABA") is False
    assert slowo_na_planszy(["AB", "CD"], "ABDCA") is False
    assert slowo_na_planszy(["AB", "CD"], "ABDC") is True


def test_wielkosc_liter_i_skos():
    assert slowo_na_planszy(["ab"], "AB") is False
    assert slowo_na_planszy(["AX", "XB"], "AB") is False
    assert slowo_na_planszy(["AX", "XB"], "AXB") is True


def test_cofanie_po_slepej_uliczce():
    # Z lewego górnego A droga w prawo utyka przy B; trzeba się cofnąć i iść w dół.
    plansza = ["AAB",
               "AXX",
               "AAC"]
    assert slowo_na_planszy(plansza, "AAAAC") is True
    assert slowo_na_planszy(plansza, "AAAAAC") is True
    assert slowo_na_planszy(plansza, "BAAAAAC") is True
    assert slowo_na_planszy(plansza, "BAAAAC") is False
    assert slowo_na_planszy(plansza, "AAAAAAC") is False
