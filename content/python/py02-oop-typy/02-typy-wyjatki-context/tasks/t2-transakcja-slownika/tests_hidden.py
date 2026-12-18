"""Testy ukryte: losowe zmiany z losowym wyjątkiem, tożsamość obiektu, zagnieżdżanie."""
import copy
import random

import pytest

from rozwiazanie import transakcja


class Blad(Exception):
    pass


def losowy_slownik(rng):
    d = {}
    for i in range(rng.randint(0, 5)):
        rodzaj = rng.randint(0, 2)
        if rodzaj == 0:
            d[f"k{i}"] = rng.randint(0, 9)
        elif rodzaj == 1:
            d[f"k{i}"] = [rng.randint(0, 9) for _ in range(rng.randint(0, 3))]
        else:
            d[f"k{i}"] = {"w": [rng.randint(0, 9)], "x": rng.randint(0, 9)}
    return d


def losowa_zmiana(rng, d):
    klucze = list(d)
    los = rng.random()
    if los < 0.3 or not klucze:
        d[f"nowy{rng.randint(0, 99)}"] = [rng.randint(0, 9)]
    elif los < 0.5:
        del d[rng.choice(klucze)]
    else:
        k = rng.choice(klucze)
        if isinstance(d[k], list):
            d[k].append(rng.randint(0, 9))
        elif isinstance(d[k], dict):
            d[k]["w"].append(rng.randint(0, 9))
            d[k]["x"] = "zmienione"
        else:
            d[k] = rng.randint(10, 99)


def test_losowe_transakcje():
    rng = random.Random(701)
    for _ in range(300):
        d = losowy_slownik(rng)
        przed = copy.deepcopy(d)
        modelowy = copy.deepcopy(d)
        stan = rng.getstate()
        wyjatek = rng.random() < 0.6
        try:
            with transakcja(d) as x:
                assert x is d
                for _ in range(rng.randint(1, 6)):
                    losowa_zmiana(rng, d)
                if wyjatek:
                    raise Blad("stop")
        except Blad:
            assert wyjatek
            assert d == przed, "po wyjątku słownik ma wrócić do stanu sprzed bloku"
        else:
            assert not wyjatek
            rng2 = random.Random()
            rng2.setstate(stan)
            rng2.random()
            for _ in range(rng2.randint(1, 6)):
                losowa_zmiana(rng2, modelowy)
            assert d == modelowy, "bez wyjątku zmiany mają zostać"


def test_ten_sam_obiekt_po_wycofaniu():
    d = {"a": 1}
    alias = d
    with pytest.raises(Blad):
        with transakcja(d):
            d["a"] = 2
            d["b"] = 3
            raise Blad
    assert alias is d
    assert alias == {"a": 1}


def test_wyjatek_nie_jest_tlumiony_ani_zamieniany():
    d = {}
    with pytest.raises(KeyError):
        with transakcja(d):
            d["x"] = 1
            {}["brak"]
    assert d == {}


def test_zagniezdzone_wartosci():
    d = {"lista": [1, [2, 3]], "s": {"g": {"h": [4]}}}
    with pytest.raises(Blad):
        with transakcja(d):
            d["lista"][1].append(99)
            d["s"]["g"]["h"].clear()
            d["s"]["nowy"] = 1
            raise Blad
    assert d == {"lista": [1, [2, 3]], "s": {"g": {"h": [4]}}}


def test_zagniezdzone_transakcje():
    d = {"a": 1}
    with transakcja(d):
        d["b"] = 2
        try:
            with transakcja(d):
                d["c"] = 3
                d["a"] = 100
                raise Blad
        except Blad:
            pass
        assert d == {"a": 1, "b": 2}
        d["d"] = 4
    assert d == {"a": 1, "b": 2, "d": 4}

    with pytest.raises(Blad):
        with transakcja(d):
            d["e"] = 5
            with transakcja(d):
                d["f"] = 6
            raise Blad
    assert d == {"a": 1, "b": 2, "d": 4}


def test_pusty_blok_i_pusty_slownik():
    d = {}
    with transakcja(d):
        pass
    assert d == {}
    with pytest.raises(Blad):
        with transakcja(d):
            d[1] = [1]
            raise Blad
    assert d == {}
