"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from rozwiazanie import *  # noqa: F403


def test_atrybuty_i_napisy():
    w = Wersja(1, 4, 2)
    assert (w.major, w.minor, w.patch) == (1, 4, 2)
    assert repr(w) == "Wersja(1, 4, 2)"
    assert str(w) == "1.4.2"


def test_z_napisu():
    assert Wersja.z_napisu("1.4.2") == Wersja(1, 4, 2)
    with pytest.raises(ValueError):
        Wersja.z_napisu("1.2")


def test_rownosc_i_hash():
    assert Wersja(1, 4, 2) == Wersja(1, 4, 2)
    assert Wersja(1, 4, 2) != Wersja(1, 4, 3)
    assert {Wersja(1, 4, 2): "stabilna"}[Wersja(1, 4, 2)] == "stabilna"
    assert len({Wersja(1, 0, 0), Wersja(1, 0, 0)}) == 1


def test_porzadek():
    assert Wersja(1, 10, 0) > Wersja(1, 9, 5)
    assert Wersja(1, 4, 2) < Wersja(2, 0, 0)
    assert sorted([Wersja(2, 0, 0), Wersja(1, 4, 2)])[0] == Wersja(1, 4, 2)


def test_niemutowalna():
    w = Wersja(1, 4, 2)
    with pytest.raises(AttributeError):
        w.major = 5
