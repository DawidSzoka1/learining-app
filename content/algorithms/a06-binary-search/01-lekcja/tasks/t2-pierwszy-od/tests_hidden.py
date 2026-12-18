"""Testy ukryte: porównanie z przeszukaniem liniowym i z bisect, wydajność O(log n) także przy samych powtórzeniach."""
import bisect
import random

from rozwiazanie import pierwszy_od
from testhelpers import w_czasie


def wzor(czasy, t):
    return next((i for i, x in enumerate(czasy) if x >= t), len(czasy))


def test_losowe():
    rng = random.Random(62)
    for _ in range(3000):
        czasy = sorted(rng.randint(0, 8) for _ in range(rng.randint(0, 12)))
        t = rng.randint(-1, 9)
        assert pierwszy_od(czasy, t) == wzor(czasy, t), (czasy, t)


def test_wydajnosc():
    n = 1_000_000
    rng = random.Random(63)
    czasy = sorted(rng.randint(0, 10_000) for _ in range(n))
    zapytania = [rng.randint(-5, 10_005) for _ in range(2000)]
    oczekiwane = [bisect.bisect_left(czasy, t) for t in zapytania]
    assert w_czasie(lambda: [pierwszy_od(czasy, t) for t in zapytania], 1.0, "wymagane O(log n)") == oczekiwane
    # cała lista to ta sama wartość: znalezienie dowolnego wystąpienia i cofanie się w lewo to O(n)
    takie_same = [5] * n
    assert w_czasie(lambda: [pierwszy_od(takie_same, 5) for _ in range(500)], 1.0, "wymagane O(log n)") == [0] * 500
    assert w_czasie(lambda: [pierwszy_od(takie_same, 6) for _ in range(500)], 1.0, "wymagane O(log n)") == [n] * 500
