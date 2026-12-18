"""Testy ukryte: porównanie z filtrowaniem wszystkich napisów (małe n), wydajność bez generowania 2²ⁿ napisów."""
import itertools

from rozwiazanie import poprawne_nawiasy
from testhelpers import w_czasie


def poprawny(napis):
    bilans = 0
    for znak in napis:
        bilans += 1 if znak == "(" else -1
        if bilans < 0:
            return False
    return bilans == 0


def wzor(n):
    return sorted("".join(p) for p in itertools.product("()", repeat=2 * n) if poprawny("".join(p)))


def test_male_n():
    for n in range(0, 8):
        wynik = poprawne_nawiasy(n)
        assert sorted(wynik) == wzor(n), n
        assert len(wynik) == len(set(wynik)), "napis powtórzony w wyniku"
        assert all(isinstance(s, str) for s in wynik), "wynik ma być listą napisów"


def test_liczby_catalana():
    # Liczba poprawnych napisów z n par to n-ta liczba Catalana.
    assert [len(poprawne_nawiasy(n)) for n in range(11)] == [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862, 16796]


def test_wydajnosc():
    # n = 12: 208 012 poprawnych napisów, a wszystkich napisów z 24 nawiasów jest 2^24 ≈ 16,8 mln.
    wynik = w_czasie(lambda: poprawne_nawiasy(12), 1.5, "nie generuj wszystkich 2²ⁿ napisów")
    assert len(wynik) == 208_012 and len(set(wynik)) == 208_012
    assert all(poprawny(s) for s in wynik[:: 1000])
