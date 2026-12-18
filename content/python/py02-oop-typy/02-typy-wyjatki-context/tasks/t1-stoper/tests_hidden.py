"""Testy ukryte: losowe wskazania sztucznego zegara, wyjątki, ponowne użycie i prawdziwy zegar."""
import random
import time

import pytest

from rozwiazanie import Stoper


class Zegar:
    """Sztuczny zegar: oddaje kolejne wskazania i liczy odczyty."""

    def __init__(self, wskazania):
        self._it = iter(wskazania)
        self.odczyty = 0

    def __call__(self):
        self.odczyty += 1
        return next(self._it)


def test_losowe_pomiary():
    rng = random.Random(601)
    for _ in range(200):
        start = rng.uniform(0, 1000)
        trwanie = rng.uniform(0, 50)
        zegar = Zegar([start, start + trwanie])
        with Stoper(zegar=zegar) as s:
            assert zegar.odczyty == 1, "zegar ma być odczytany raz na wejściu"
        assert zegar.odczyty == 2, "zegar ma być odczytany raz na wyjściu"
        assert isinstance(s.czas, float)
        assert s.czas == pytest.approx(trwanie)


def test_ponowne_uzycie_tego_samego_obiektu():
    pomiary = {}
    s = Stoper("x", pomiary, zegar=Zegar([0.0, 1.0, 5.0, 8.0]))
    with s:
        pass
    assert s.czas == pytest.approx(1.0)
    with s:
        assert s.czas is None, "w trakcie nowego bloku czas ma być None"
    assert s.czas == pytest.approx(3.0)
    assert pomiary == {"x": [pytest.approx(1.0), pytest.approx(3.0)]}


def test_rozne_nazwy_w_jednym_slowniku():
    pomiary = {"stary": [9.0]}
    with Stoper("a", pomiary, zegar=Zegar([0, 2])):
        pass
    with Stoper("b", pomiary, zegar=Zegar([0, 3])):
        pass
    with Stoper("a", pomiary, zegar=Zegar([0, 4])):
        pass
    assert pomiary == {"stary": [9.0], "a": [2, 4], "b": [3]}


def test_wyjatek_nie_jest_tlumiony_i_trafia_do_pomiarow():
    pomiary = {}

    class MojBlad(Exception):
        pass

    s = Stoper("praca", pomiary, zegar=Zegar([10.0, 10.25]))
    with pytest.raises(MojBlad):
        with s:
            raise MojBlad("ups")
    assert s.czas == pytest.approx(0.25)
    assert pomiary == {"praca": [pytest.approx(0.25)]}


def test_bez_slownika_i_pusty_slownik():
    with Stoper("n", zegar=Zegar([1, 2])) as s:
        pass
    assert s.czas == 1
    pusty = {}
    with Stoper("n", pusty, zegar=Zegar([1, 2])):
        pass
    assert pusty == {"n": [1]}, "pusty słownik to też słownik: sprawdzaj `is not None`, nie prawdziwość"


def test_zagniezdzone():
    pomiary = {}
    zegar = Zegar([0.0, 1.0, 4.0, 10.0])
    with Stoper("zew", pomiary, zegar=zegar) as zew:
        with Stoper("wew", pomiary, zegar=zegar) as wew:
            pass
    assert wew.czas == pytest.approx(3.0)
    assert zew.czas == pytest.approx(10.0)


def test_domyslny_zegar_dziala():
    with Stoper() as s:
        time.sleep(0.02)
    assert 0.015 <= s.czas < 2.0
