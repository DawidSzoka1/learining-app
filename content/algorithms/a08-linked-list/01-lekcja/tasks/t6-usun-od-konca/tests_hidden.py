"""Testy ukryte: porównanie z usuwaniem ze zwykłej listy, wszystkie k od -1 do n + 2."""
import random

from pomocnicze import do_listy, z_listy
from rozwiazanie import usun_od_konca


def wzor(wartosci, k):
    if 1 <= k <= len(wartosci):
        return wartosci[: len(wartosci) - k] + wartosci[len(wartosci) - k + 1 :]
    return list(wartosci)


def test_losowe():
    rng = random.Random(85)
    for _ in range(500):
        wartosci = [rng.randint(0, 9) for _ in range(rng.randint(0, 9))]
        for k in range(-1, len(wartosci) + 3):
            assert do_listy(usun_od_konca(z_listy(wartosci), k)) == wzor(wartosci, k), (wartosci, k)


def test_pozostale_wezly_bez_zmian():
    glowa = z_listy([1, 2, 3, 4])
    trzeci = glowa.nastepny.nastepny
    wynik = usun_od_konca(glowa, 3)  # usuwa 2
    assert wynik is glowa and wynik.nastepny is trzeci


def test_dluga_lista():
    n = 100_000
    assert do_listy(usun_od_konca(z_listy(list(range(n))), n))[:2] == [1, 2]
    assert do_listy(usun_od_konca(z_listy(list(range(n))), 1))[-1] == n - 2
