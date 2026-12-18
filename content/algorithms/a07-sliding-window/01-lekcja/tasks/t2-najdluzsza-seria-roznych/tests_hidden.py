"""Testy ukryte: porównanie z przeglądem wszystkich fragmentów, wydajność O(n)."""
import random

from rozwiazanie import najdluzsza_seria_roznych
from testhelpers import w_czasie


def wzor(tokeny):
    n = len(tokeny)
    return max((j - i for i in range(n + 1) for j in range(i, n + 1) if len(set(tokeny[i:j])) == j - i), default=0)


def test_losowe():
    rng = random.Random(72)
    for _ in range(2000):
        tokeny = [rng.randint(0, rng.randint(1, 8)) for _ in range(rng.randint(0, 12))]
        assert najdluzsza_seria_roznych(tokeny) == wzor(tokeny), tokeny


def test_napisy_jako_tokeny():
    assert najdluzsza_seria_roznych(["a", "b", "a", "c", "d", "b"]) == 4
    assert najdluzsza_seria_roznych(list("abba")) == 2


def test_wydajnosc():
    n = 300_000
    rozne = list(range(n))  # cała lista bez powtórzeń: okno rośnie do n
    assert w_czasie(lambda: najdluzsza_seria_roznych(rozne), 1.0, "wymagane O(n)") == n
    cykl = [i % 50_000 for i in range(n)]  # okno zawsze ma 50 tys. elementów
    assert w_czasie(lambda: najdluzsza_seria_roznych(cykl), 1.0, "wymagane O(n)") == 50_000
