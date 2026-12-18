"""Testy ukryte: losowe porównanie z prostą wersją wzorcową, zakaz sortowania, wydajność."""
import random

import rozwiazanie
from rozwiazanie import dwa_najlepsze
from testhelpers import bez_wywolan, w_czasie


def wzor(wyniki):
    a = sorted(wyniki, reverse=True)
    return a[0], a[1]


def test_losowe():
    rng = random.Random(1)
    for _ in range(500):
        lista = [rng.randint(-20, 20) for _ in range(rng.randint(2, 12))]
        assert dwa_najlepsze(list(lista)) == wzor(lista), lista


def test_bez_sortowania():
    bez_wywolan(rozwiazanie, "sorted", "sort", "nlargest")


def test_wydajnosc():
    rng = random.Random(2)
    lista = [rng.randint(-10**9, 10**9) for _ in range(500_000)]
    assert w_czasie(lambda: dwa_najlepsze(lista), 2.0) == wzor(lista)
