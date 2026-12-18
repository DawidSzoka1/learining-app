"""Testy ukryte: porównanie z przeglądem wszystkich zestawów monet, wydajność O(kwota · k)."""
import itertools
import random

from rozwiazanie import min_monet
from testhelpers import w_czasie


def wzor(nominaly, kwota):
    # Sprawdza każdą kombinację „ile sztuk którego nominału”.
    zakresy = [range(kwota // c + 1) for c in nominaly]
    najlepsza = -1
    for ile in itertools.product(*zakresy):
        if sum(i * c for i, c in zip(ile, nominaly)) == kwota:
            if najlepsza == -1 or sum(ile) < najlepsza:
                najlepsza = sum(ile)
    return najlepsza


def test_losowe():
    rng = random.Random(1305)
    for _ in range(300):
        nominaly = rng.sample(range(1, 13), rng.randint(1, 4))
        kwota = rng.randint(0, 30)
        kopia = list(nominaly)
        assert min_monet(nominaly, kwota) == wzor(nominaly, kwota), (nominaly, kwota)
        assert nominaly == kopia, "lista nominałów została zmieniona"


def test_zachlannie_sie_nie_da():
    assert min_monet([1, 15, 25], 30) == 2
    assert min_monet([4, 5], 7) == -1
    assert min_monet([4, 5], 8) == 2
    assert min_monet([7, 10], 21) == 3
    assert min_monet([100], 99) == -1


def test_wydajnosc():
    # Rozmiar, na którym rekurencja bez zapamiętywania robi dziesiątki milionów wywołań.
    assert w_czasie(lambda: min_monet([2, 3], 61), 1.0, "rekurencja bez zapamiętywania jest wykładnicza") == 21
    nominaly = [7, 13, 29, 53, 101]
    wynik = w_czasie(lambda: min_monet(nominaly, 60_000), 2.0, "wymagane O(kwota · k)")
    assert wynik == 598
    # Głęboka rekurencja też nie może być potrzebna.
    assert min_monet([1], 20_000) == 20_000
