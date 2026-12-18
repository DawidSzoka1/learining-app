"""Testy ukryte: losowe słowa, kolejność grup i słów, wydajność."""
import random

from rozwiazanie import grupuj_anagramy
from testhelpers import w_czasie


def wzor(slowa):
    grupy = []
    for s in slowa:
        for g in grupy:
            if sorted(g[0]) == sorted(s):
                g.append(s)
                break
        else:
            grupy.append([s])
    return grupy


def test_losowe():
    rng = random.Random(13)
    for _ in range(300):
        slowa = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(0, 10))]
        assert grupuj_anagramy(slowa) == wzor(slowa), slowa


def test_powtorzone_slowo():
    assert grupuj_anagramy(["ab", "ab", "ba"]) == [["ab", "ab", "ba"]]


def test_wydajnosc():
    rng = random.Random(14)
    slowa = ["".join(rng.choice("abcdefghij") for _ in range(8)) for _ in range(100_000)]
    wynik = w_czasie(lambda: grupuj_anagramy(slowa), 2.0, "porównywanie każdego słowa z każdą grupą to O(n²)")
    assert sum(len(g) for g in wynik) == len(slowa)
