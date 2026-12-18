"""Testy ukryte: losowe porównanie z niezależnie napisaną wersją wzorcową."""
import random

from rozwiazanie import podziel_na_kawalki


def wzor(tokeny, rozmiar, nakladka):
    krok = rozmiar - nakladka
    wynik = []
    for start in range(0, max(len(tokeny), 1), krok):
        if start >= len(tokeny):
            break
        wynik.append(tokeny[start:start + rozmiar])
        if start + rozmiar >= len(tokeny):
            break
    return wynik


def test_losowe():
    rng = random.Random(5)
    for _ in range(1000):
        n = rng.randint(0, 20)
        rozmiar = rng.randint(1, 8)
        nakladka = rng.randint(0, rozmiar - 1)
        tokeny = list(range(n))
        assert podziel_na_kawalki(tokeny, rozmiar, nakladka) == wzor(tokeny, rozmiar, nakladka), (n, rozmiar, nakladka)


def test_nakladka_zero_i_rowna_dlugosc():
    assert podziel_na_kawalki([1, 2, 3], 3, 0) == [[1, 2, 3]]
    assert podziel_na_kawalki([1, 2, 3, 4], 3, 2) == [[1, 2, 3], [2, 3, 4]]
