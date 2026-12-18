"""Testy ukryte: porównanie z sumowaniem okna od nowa i wydajność O(1) na wywołanie."""
import random

import pytest

from rozwiazanie import stworz_srednia_kroczaca
from testhelpers import w_czasie


def test_losowe():
    rng = random.Random(401)
    for _ in range(200):
        n = rng.randint(1, 8)
        dodaj = stworz_srednia_kroczaca(n)
        historia = []
        for _ in range(rng.randint(1, 40)):
            x = rng.randint(-100, 100)
            historia.append(x)
            okno = historia[-n:]
            wynik = dodaj(x)
            assert isinstance(wynik, float)
            assert wynik == pytest.approx(sum(okno) / len(okno)), (n, historia)


def test_wiele_niezaleznych():
    funkcje = [stworz_srednia_kroczaca(k) for k in (1, 2, 5)]
    for x in (4, 8, 12, 16):
        wyniki = [f(x) for f in funkcje]
    assert wyniki == [16.0, 14.0, 10.0]


def test_n_rowne_1():
    dodaj = stworz_srednia_kroczaca(1)
    assert [dodaj(x) for x in (3, -7, 0)] == [3.0, -7.0, 0.0]


@pytest.mark.parametrize("n", [0, -1, -10])
def test_zle_n(n):
    with pytest.raises(ValueError):
        stworz_srednia_kroczaca(n)


def test_zwraca_funkcje():
    dodaj = stworz_srednia_kroczaca(2)
    assert callable(dodaj)


def test_wydajnosc():
    n = 20_000
    pomiary = [i % 1000 for i in range(60_000)]
    dodaj = stworz_srednia_kroczaca(n)

    def przebieg():
        ostatni = None
        for x in pomiary:
            ostatni = dodaj(x)
        return ostatni

    wynik = w_czasie(przebieg, 1.0, "dodaj ma działać w O(1), bez sumowania całego okna")
    assert wynik == pytest.approx(sum(pomiary[-n:]) / n)
