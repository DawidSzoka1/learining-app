"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from rozwiazanie import *  # noqa: F403


def test_przyklad():
    dodaj = stworz_srednia_kroczaca(3)
    assert dodaj(10) == 10.0
    assert dodaj(20) == 15.0
    assert dodaj(30) == 20.0
    assert dodaj(40) == 30.0


def test_niezalezny_stan():
    a = stworz_srednia_kroczaca(3)
    b = stworz_srednia_kroczaca(2)
    a(10)
    assert b(1) == 1.0
    assert a(20) == 15.0


def test_zle_n():
    with pytest.raises(ValueError):
        stworz_srednia_kroczaca(0)
