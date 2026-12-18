"""Testy ukryte: losowe porównanie z krotkami (major, minor, patch) i przypadki brzegowe."""
import random

import pytest

from rozwiazanie import Wersja


def test_losowe_porownania_jak_krotki():
    rng = random.Random(202)
    for _ in range(500):
        a = tuple(rng.randint(0, 12) for _ in range(3))
        b = tuple(rng.randint(0, 12) for _ in range(3)) if rng.random() < 0.8 else a
        wa, wb = Wersja(*a), Wersja(*b)
        assert (wa == wb) == (a == b)
        assert (wa != wb) == (a != b)
        assert (wa < wb) == (a < b)
        assert (wa <= wb) == (a <= b)
        assert (wa > wb) == (a > b)
        assert (wa >= wb) == (a >= b)
        if a == b:
            assert hash(wa) == hash(wb)


def test_sortowanie_i_zbior():
    rng = random.Random(203)
    krotki = [tuple(rng.randint(0, 5) for _ in range(3)) for _ in range(300)]
    wersje = [Wersja(*k) for k in krotki]
    assert [(w.major, w.minor, w.patch) for w in sorted(wersje)] == sorted(krotki)
    assert len(set(wersje)) == len(set(krotki))
    assert max(wersje) == Wersja(*max(krotki))


def test_slownik():
    d = {}
    for k in [(1, 0, 0), (1, 0, 0), (0, 1, 0), (1, 0, 0)]:
        d[Wersja(*k)] = d.get(Wersja(*k), 0) + 1
    assert d == {Wersja(1, 0, 0): 3, Wersja(0, 1, 0): 1}


def test_z_napisu_poprawne():
    rng = random.Random(204)
    for _ in range(100):
        k = tuple(rng.randint(0, 300) for _ in range(3))
        w = Wersja.z_napisu(".".join(map(str, k)))
        assert isinstance(w, Wersja)
        assert (w.major, w.minor, w.patch) == k
        assert str(w) == ".".join(map(str, k))
        assert Wersja.z_napisu(str(w)) == w
    assert Wersja.z_napisu("1.10.0") > Wersja.z_napisu("1.9.5")


@pytest.mark.parametrize("napis", ["", "1", "1.2", "1.2.3.4", "1.x.3", "1.-2.3", "a.b.c", "1..3", "1.2.", "1,2,3"])
def test_z_napisu_bledne(napis):
    with pytest.raises(ValueError):
        Wersja.z_napisu(napis)


def test_porownanie_z_innym_typem():
    w = Wersja(1, 0, 0)
    assert (w == "1.0.0") is False
    assert (w == (1, 0, 0)) is False
    assert (w != None) is True  # noqa: E711
    assert w != 1
    with pytest.raises(TypeError):
        w < 5  # noqa: B015


def test_repr():
    assert repr(Wersja(0, 0, 0)) == "Wersja(0, 0, 0)"
    assert repr(Wersja(12, 3, 45)) == "Wersja(12, 3, 45)"
    assert [str(w) for w in [Wersja(10, 0, 1)]] == ["10.0.1"]


def test_niemutowalnosc():
    w = Wersja(1, 2, 3)
    h = hash(w)
    for nazwa in ("major", "minor", "patch"):
        with pytest.raises(AttributeError):
            setattr(w, nazwa, 99)
    assert (w.major, w.minor, w.patch) == (1, 2, 3)
    assert hash(w) == h
