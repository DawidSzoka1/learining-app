"""Testy ukryte: losowe listy, zakaz sortowania, wydajność O(n)."""
import random

import rozwiazanie
from rozwiazanie import kwadraty_rosnaco
from testhelpers import bez_wywolan, w_czasie


def test_losowe():
    rng = random.Random(33)
    for _ in range(1000):
        a = sorted(rng.randint(-10, 10) for _ in range(rng.randint(0, 10)))
        assert kwadraty_rosnaco(a) == sorted(x * x for x in a), a


def test_bez_sortowania():
    bez_wywolan(rozwiazanie, "sorted", "sort")


def test_wydajnosc():
    a = list(range(-500_000, 500_000))
    w = w_czasie(lambda: kwadraty_rosnaco(a), 2.0, "wymagane O(n)")
    assert w[:3] == [0, 1, 1] and w[-1] == 500_000 ** 2
