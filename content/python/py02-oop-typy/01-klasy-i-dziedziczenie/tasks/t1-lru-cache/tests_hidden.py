"""Testy ukryte: losowe porównanie z prostym modelem na liście i wydajność O(1) na operację."""
import random

import pytest

from rozwiazanie import LRUCache
from testhelpers import w_czasie


class Model:
    """Prosty wzorzec: lista par (klucz, wartość) od najdawniej do ostatnio używanego."""

    def __init__(self, pojemnosc):
        self.pojemnosc = pojemnosc
        self.pary = []

    def _indeks(self, klucz):
        for i, (k, _) in enumerate(self.pary):
            if k == klucz:
                return i
        return None

    def get(self, klucz, domyslna=None):
        i = self._indeks(klucz)
        if i is None:
            return domyslna
        para = self.pary.pop(i)
        self.pary.append(para)
        return para[1]

    def put(self, klucz, wartosc):
        i = self._indeks(klucz)
        if i is not None:
            self.pary.pop(i)
        elif len(self.pary) >= self.pojemnosc:
            self.pary.pop(0)
        self.pary.append((klucz, wartosc))

    def zawiera(self, klucz):
        return self._indeks(klucz) is not None


def test_losowe_operacje():
    rng = random.Random(501)
    for _ in range(150):
        pojemnosc = rng.randint(1, 5)
        cache, model = LRUCache(pojemnosc), Model(pojemnosc)
        for krok in range(80):
            klucz = rng.randint(0, 7)
            los = rng.random()
            if los < 0.45:
                wartosc = rng.randint(0, 99)
                cache.put(klucz, wartosc)
                model.put(klucz, wartosc)
            elif los < 0.8:
                assert cache.get(klucz, "BRAK") == model.get(klucz, "BRAK"), (pojemnosc, krok)
            else:
                assert (klucz in cache) == model.zawiera(klucz), (pojemnosc, krok)
            assert len(cache) == len(model.pary)
            assert len(cache) <= pojemnosc


def test_in_nie_zmienia_kolejnosci():
    c = LRUCache(2)
    c.put("a", 1)
    c.put("b", 2)
    assert "a" in c  # nie liczy się jako użycie
    c.put("c", 3)
    assert "a" not in c
    assert "b" in c and "c" in c


def test_nieudany_get_niczego_nie_zmienia():
    c = LRUCache(2)
    c.put("a", 1)
    assert c.get("x") is None
    assert len(c) == 1
    assert "x" not in c


def test_wartosc_none_i_falszywa():
    c = LRUCache(2)
    c.put("a", None)
    c.put("b", 0)
    assert "a" in c
    assert c.get("a", "domyslna") is None
    assert c.get("b", "domyslna") == 0
    c.get("a")
    c.put("c", 3)
    assert "b" not in c and "a" in c


def test_pojemnosc_1():
    c = LRUCache(1)
    c.put(1, "x")
    c.put(2, "y")
    assert 1 not in c
    assert c.get(2) == "y"
    assert len(c) == 1


@pytest.mark.parametrize("pojemnosc", [0, -1, -100])
def test_zla_pojemnosc(pojemnosc):
    with pytest.raises(ValueError):
        LRUCache(pojemnosc)


def test_wydajnosc():
    n = 20_000
    rng = random.Random(502)
    klucze = [rng.randrange(n) for _ in range(60_000)]
    cache = LRUCache(n)
    for i in range(n):
        cache.put(i, i)

    def przebieg():
        suma = 0
        for i, k in enumerate(klucze):
            suma += cache.get(k)
            if i % 3 == 0:
                cache.put(k, k)
        return suma

    assert w_czasie(przebieg, 1.0, "get i put mają działać w O(1)") == sum(klucze)
    assert len(cache) == n
