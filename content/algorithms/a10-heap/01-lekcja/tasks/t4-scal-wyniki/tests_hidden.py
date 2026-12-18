"""Testy ukryte: porównanie z posortowaniem całości, wejście bez zmian, zakaz sortowania, wydajność O(n log k)."""
import random

import rozwiazanie
from rozwiazanie import scal_wyniki
from testhelpers import bez_wywolan, w_czasie


def test_losowe():
    rng = random.Random(106)
    for _ in range(800):
        listy = [sorted(rng.randint(-5, 9) for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(0, 6))]
        kopia = [list(x) for x in listy]
        assert scal_wyniki(listy) == sorted(x for lista in listy for x in lista), listy
        assert listy == kopia, "listy wejściowe zostały zmienione"


def test_bez_sortowania():
    bez_wywolan(rozwiazanie, "sorted", "sort", "merge")


def test_dlugie_i_krotkie():
    assert scal_wyniki([[1], list(range(2, 100)), []]) == list(range(1, 100))
    assert scal_wyniki([[0.5, 2.5], [1, 2]]) == [0.5, 1, 2, 2.5]


def test_wydajnosc():
    # 2000 list po 100 liczb: wybieranie minimum przez przegląd wszystkich list kosztuje O(n·k).
    rng = random.Random(107)
    listy = [sorted(rng.randint(0, 10**6) for _ in range(100)) for _ in range(2000)]
    oczekiwane = sorted(x for lista in listy for x in lista)
    assert w_czasie(lambda: scal_wyniki(listy), 2.0, "wymagane O(n log k)") == oczekiwane
