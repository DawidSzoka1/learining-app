"""Testy ukryte: porównanie z wypisaniem wszystkich ciągów ruchów, wydajność O(n · k)."""
import random

from rozwiazanie import ile_sposobow
from testhelpers import w_czasie


def wzor(n, kroki):
    # Wprost z definicji: pierwszy ruch to któryś z kroków, reszta to to samo zadanie dla mniejszego n.
    if n == 0:
        return 1
    return sum(wzor(n - k, kroki) for k in kroki if k <= n)


def test_losowe():
    rng = random.Random(1301)
    for _ in range(400):
        n = rng.randint(0, 14)
        kroki = rng.sample(range(1, 7), rng.randint(1, 4))
        kopia = list(kroki)
        assert ile_sposobow(n, kroki) == wzor(n, kroki), (n, kroki)
        assert kroki == kopia, "lista kroków została zmieniona"


def test_duze_liczby():
    # Dla kroków 1 i 2 wyniki to kolejne liczby Fibonacciego.
    assert ile_sposobow(90, [1, 2]) == 4660046610375530309
    assert ile_sposobow(300, [3]) == 1
    assert ile_sposobow(301, [3]) == 0
    assert ile_sposobow(50, [50, 60]) == 1


def test_wydajnosc():
    # Najpierw rozmiar, na którym rekurencja bez zapamiętywania liczy kilkanaście milionów wywołań.
    wynik = w_czasie(lambda: ile_sposobow(27, [1, 2, 3]), 1.0, "rekurencja bez zapamiętywania jest wykładnicza")
    assert wynik == 8646064
    kroki = list(range(1, 21))
    duzy = w_czasie(lambda: ile_sposobow(3000, kroki), 2.0, "wymagane O(n · k)")
    assert duzy > 10**800
    # Głębokość rekurencji: rozwiązanie nie może zależeć od domyślnego limitu 1000 ramek.
    assert ile_sposobow(5000, [1]) == 1
