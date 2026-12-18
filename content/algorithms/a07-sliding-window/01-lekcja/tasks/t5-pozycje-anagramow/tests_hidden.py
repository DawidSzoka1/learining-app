"""Testy ukryte: porównanie z sortowaniem każdego fragmentu, wydajność O(n) przy długim wzorze."""
import random

from rozwiazanie import pozycje_anagramow
from testhelpers import w_czasie


def wzor(tekst, w):
    m = len(w)
    return [i for i in range(len(tekst) - m + 1) if sorted(tekst[i : i + m]) == sorted(w)]


def test_losowe():
    rng = random.Random(75)
    for _ in range(3000):
        tekst = "".join(rng.choice("abcA") for _ in range(rng.randint(0, 14)))
        w = "".join(rng.choice("abcA") for _ in range(rng.randint(1, 5)))
        assert pozycje_anagramow(tekst, w) == wzor(tekst, w), (tekst, w)


def test_wydajnosc():
    # wzór ma 50 tys. liter: liczenie liter każdego fragmentu od zera to O(n · m)
    m = 50_000
    tekst = "ab" * 100_000
    w = "a" * (m // 2) + "b" * (m // 2)
    wynik = w_czasie(lambda: pozycje_anagramow(tekst, w), 2.0, "wymagane O(n)")
    assert wynik == list(range(len(tekst) - m + 1))
    rng = random.Random(76)
    losowy = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(200_000))
    w_czasie(lambda: pozycje_anagramow(losowy, losowy[1000 : 1000 + m]), 2.0, "wymagane O(n)")
