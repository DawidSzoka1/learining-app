"""Testy ukryte: porównanie z sortowaniem prefiksu, wydajność O(log n) na pomiar."""
import random

from rozwiazanie import mediany_na_biezaco
from testhelpers import w_czasie


def wzor(czasy):
    wynik = []
    for i in range(1, len(czasy) + 1):
        s = sorted(czasy[:i])
        wynik.append(float(s[i // 2]) if i % 2 else (s[i // 2 - 1] + s[i // 2]) / 2)
    return wynik


def test_losowe():
    rng = random.Random(108)
    for _ in range(600):
        czasy = [rng.randint(-10, 10) for _ in range(rng.randint(0, 15))]
        kopia = list(czasy)
        wynik = mediany_na_biezaco(czasy)
        assert wynik == wzor(czasy), czasy
        assert all(type(m) is float for m in wynik), "mediany mają być typu float"
        assert czasy == kopia, "lista czasów została zmieniona"


def test_rosnace_i_malejace():
    assert mediany_na_biezaco(list(range(1, 8))) == [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
    assert mediany_na_biezaco(list(range(7, 0, -1))) == [7.0, 6.5, 6.0, 5.5, 5.0, 4.5, 4.0]


def test_wydajnosc():
    # 400 000 pomiarów, coraz krótszych. Sortowanie przy każdym pomiarze albo wstawianie do posortowanej
    # listy (insort na sam początek) to co najmniej O(n) na pomiar.
    czasy = list(range(400_000, 0, -1))
    wynik = w_czasie(lambda: mediany_na_biezaco(czasy), 3.0, "wymagane O(log n) na pomiar")
    assert wynik[-1] == 200_000.5 and wynik[0] == 400_000.0
