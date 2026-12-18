"""Testy ukryte: porównanie z itertools.groupby i długie serie."""
import random
from itertools import groupby

from rozwiazanie import skompresuj
from testhelpers import w_czasie


def wzor(t):
    wynik = []
    for znak, seria in groupby(t):
        n = len(list(seria))
        wynik.append(znak + (str(n) if n > 1 else ""))
    return "".join(wynik)


def test_losowe():
    rng = random.Random(21)
    for _ in range(1000):
        t = "".join(rng.choice("aab") for _ in range(rng.randint(0, 15)))
        assert skompresuj(t) == wzor(t), t


def test_dlugie_serie():
    assert skompresuj("a" * 100 + "b") == "a100b"
    assert skompresuj("aA" * 3) == "aAaAaA"


def test_wydajnosc():
    t = "ab" * 300_000 + "c" * 400_000
    assert w_czasie(lambda: skompresuj(t), 2.0, "wymagane O(n)").endswith("c400000")
