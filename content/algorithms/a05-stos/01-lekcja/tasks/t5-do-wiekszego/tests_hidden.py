"""Testy ukryte: porównanie z podwójną pętlą, wydajność O(n) na danych, które psują wersję O(n²)."""
import random

from rozwiazanie import do_wiekszego
from testhelpers import w_czasie


def wzor(czasy):
    wynik = []
    for i, x in enumerate(czasy):
        dalej = [j for j in range(i + 1, len(czasy)) if czasy[j] > x]
        wynik.append(dalej[0] - i if dalej else 0)
    return wynik


def test_losowe():
    rng = random.Random(55)
    for _ in range(2000):
        czasy = [rng.randint(-3, 6) for _ in range(rng.randint(0, 12))]
        kopia = list(czasy)
        assert do_wiekszego(czasy) == wzor(czasy), czasy
        assert czasy == kopia, "lista wejściowa została zmieniona"


def test_rowne_wartosci():
    assert do_wiekszego([4, 4, 4]) == [0, 0, 0]
    assert do_wiekszego([3, 3, 1, 3, 4]) == [4, 3, 1, 1, 0]


def test_wydajnosc():
    n = 200_000
    malejace = list(range(n, 0, -1))
    assert w_czasie(lambda: do_wiekszego(malejace), 1.5, "wymagane O(n)") == [0] * n
    rowne = [7] * n + [8]
    assert w_czasie(lambda: do_wiekszego(rowne), 1.5, "wymagane O(n)") == [n - i for i in range(n)] + [0]
