"""Testy ukryte: porównanie z wersją na wycinkach listy, leniwość i pamięć O(n)."""
import random
import types

import pytest

from rozwiazanie import okna
from testhelpers import szczyt_pamieci


def wzorzec(lista, n):
    return [tuple(lista[i : i + n]) for i in range(len(lista) - n + 1)]


class Zrodlo:
    """Iterator jednorazowy, który liczy, ile elementów z niego pobrano."""

    def __init__(self, elementy):
        self._it = iter(elementy)
        self.pobrane = 0

    def __iter__(self):
        return self

    def __next__(self):
        wartosc = next(self._it)
        self.pobrane += 1
        return wartosc


def test_losowe():
    rng = random.Random(301)
    for _ in range(400):
        lista = [rng.randint(0, 9) for _ in range(rng.randint(0, 12))]
        n = rng.randint(1, 6)
        assert list(okna(lista, n)) == wzorzec(lista, n), (lista, n)
        assert list(okna(iter(lista), n)) == wzorzec(lista, n), (lista, n)


def test_to_generator_i_krotki():
    wynik = okna([1, 2, 3], 2)
    assert isinstance(wynik, types.GeneratorType), "okna ma być funkcją generatorową (yield)"
    for okno in okna([1, 2, 3, 4], 3):
        assert isinstance(okno, tuple) and len(okno) == 3


def test_okna_sa_niezalezne():
    wszystkie = list(okna([[1], [2], [3]], 2))
    assert wszystkie[0] is not wszystkie[1]
    assert wszystkie == [([1], [2]), ([2], [3])]


def test_leniwosc():
    zrodlo = Zrodlo(range(1000))
    g = okna(zrodlo, 4)
    assert zrodlo.pobrane == 0, "przed pierwszym next() nie wolno niczego pobierać"
    assert next(g) == (0, 1, 2, 3)
    assert zrodlo.pobrane <= 4
    for k in range(2, 50):
        next(g)
        assert zrodlo.pobrane <= 4 + k - 1, "pobrano ze źródła więcej, niż potrzeba na k okien"


def test_n_rowne_1_i_dlugosc():
    assert list(okna([5, 6, 7], 1)) == [(5,), (6,), (7,)]
    assert list(okna([5, 6, 7], 3)) == [(5, 6, 7)]
    assert list(okna([], 1)) == []


@pytest.mark.parametrize("n", [0, -1, -5])
def test_zle_n(n):
    with pytest.raises(ValueError):
        next(okna([1, 2, 3], n))


def test_pamiec_stala():
    n = 200_000

    def przebieg():
        return sum(a + b + c for a, b, c in okna(iter(range(n)), 3))

    wynik, bajty = szczyt_pamieci(przebieg)
    assert wynik == sum(3 * i + 3 for i in range(n - 2))
    assert bajty < 100_000, f"szczyt pamięci {bajty} B: okna nie mogą gromadzić całego strumienia"
