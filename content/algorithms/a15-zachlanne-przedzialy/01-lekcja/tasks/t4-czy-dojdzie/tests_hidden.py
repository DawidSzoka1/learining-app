"""Testy ukryte: porównanie z BFS po polach, wydajność O(n) i pamięć O(1)."""
import random
from collections import deque

from rozwiazanie import czy_dojdzie
from testhelpers import szczyt_pamieci, w_czasie


def wzor(skoki):
    n = len(skoki)
    widziane = {0}
    kolejka = deque([0])
    while kolejka:
        i = kolejka.popleft()
        for j in range(i + 1, min(n, i + skoki[i] + 1)):
            if j not in widziane:
                widziane.add(j)
                kolejka.append(j)
    return n - 1 in widziane


def test_losowe():
    rng = random.Random(1507)
    for _ in range(1500):
        skoki = [rng.choice([0, 0, 1, 1, 2, 3, 4]) for _ in range(rng.randint(1, 15))]
        kopia = list(skoki)
        assert czy_dojdzie(skoki) == wzor(skoki), skoki
        assert skoki == kopia, "lista wejściowa została zmieniona"


def test_zera_w_srodku():
    assert czy_dojdzie([5, 0, 0, 0, 0, 0]) is True
    assert czy_dojdzie([4, 0, 0, 0, 0, 1]) is False
    assert czy_dojdzie([1, 2, 0, 1, 0]) is True
    assert czy_dojdzie([1] * 1000 + [0, 0]) is False


def test_wydajnosc_czas():
    # Długie skoki: zaznaczanie wszystkich pól w zasięgu kosztuje około n² / 2 operacji.
    n = 25_000
    dalekie = [n] * (n - 1) + [0]
    dalekie[0] = 1
    assert w_czasie(lambda: czy_dojdzie(dalekie), 0.5, "wymagane O(n)") is True
    rng = random.Random(1508)
    duze = [rng.randint(1, 3) for _ in range(1_000_000)] + [0, 0, 0, 0, 0]
    assert w_czasie(lambda: czy_dojdzie(duze), 2.0, "wymagane O(n)") is False


def test_wydajnosc_pamiec():
    skoki = [1] * 300_000
    wynik, szczyt = szczyt_pamieci(lambda: czy_dojdzie(skoki))
    assert wynik is True
    assert szczyt < 20_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1), wystarczy jedna liczba z zasięgiem"
