"""Testy ukryte: porównanie z filtrowaniem zwykłej listy, długie serie usuwanych wartości."""
import random

from pomocnicze import do_listy, z_listy
from rozwiazanie import usun_wartosc


def test_losowe():
    rng = random.Random(80)
    for _ in range(3000):
        wartosci = [rng.randint(0, 3) for _ in range(rng.randint(0, 10))]
        x = rng.randint(0, 4)
        assert do_listy(usun_wartosc(z_listy(wartosci), x)) == [v for v in wartosci if v != x], (wartosci, x)


def test_zostaja_te_same_wezly():
    glowa = z_listy([1, 2, 3, 2])
    drugi_trzeci = glowa.nastepny.nastepny
    wynik = usun_wartosc(glowa, 2)
    assert wynik is glowa and wynik.nastepny is drugi_trzeci
    assert do_listy(wynik) == [1, 3]


def test_dluga_seria():
    n = 100_000
    assert usun_wartosc(z_listy([7] * n), 7) is None
    assert do_listy(usun_wartosc(z_listy([7] * n + [1] + [7] * n), 7)) == [1]
