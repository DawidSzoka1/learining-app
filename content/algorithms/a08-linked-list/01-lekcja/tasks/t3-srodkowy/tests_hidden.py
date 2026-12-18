"""Testy ukryte: porównanie z indeksowaniem zwykłej listy, lista bez zmian, pamięć O(1)."""
import random

from pomocnicze import do_listy, z_listy
from rozwiazanie import srodkowy
from testhelpers import szczyt_pamieci


def test_losowe():
    rng = random.Random(82)
    for _ in range(2000):
        wartosci = [rng.randint(0, 9) for _ in range(rng.randint(0, 12))]
        glowa = z_listy(wartosci)
        oczekiwane = wartosci[len(wartosci) // 2] if wartosci else None
        assert srodkowy(glowa) == oczekiwane, wartosci
        assert do_listy(glowa) == wartosci, "lista została zmieniona"


def test_kolejne_dlugosci():
    for n in range(1, 30):
        assert srodkowy(z_listy(list(range(n)))) == n // 2, n


def test_wydajnosc_pamiec():
    glowa = z_listy(list(range(100_001)))
    wynik, szczyt = szczyt_pamieci(lambda: srodkowy(glowa))
    assert wynik == 50_000
    assert szczyt < 50_000, f"dodatkowa pamięć {szczyt} B: cel to O(1) (bez przepisywania do listy)"
