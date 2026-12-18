"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from rozwiazanie import *  # noqa: F403


def test_przyklad_z_tresci():
    api = Szpieg(side_effect=[TimeoutError("raz"), 4.0])
    with pytest.raises(TimeoutError):
        api("EUR")
    assert api("EUR", cache=False) == 4.0
    assert api.liczba_wywolan == 2
    assert api.wywolania == [(("EUR",), {}), (("EUR",), {"cache": False})]
    api.sprawdz_ostatnie("EUR", cache=False)
    with pytest.raises(AssertionError):
        api.sprawdz_ostatnie("USD")


def test_return_value():
    s = Szpieg(return_value=7)
    assert s() == 7
    assert s(1, 2) == 7
    s.return_value = "x"
    assert s() == "x"


def test_sprawdz_raz():
    s = Szpieg()
    with pytest.raises(AssertionError):
        s.sprawdz_raz()
    s(1)
    s.sprawdz_raz(1)
    s(1)
    with pytest.raises(AssertionError):
        s.sprawdz_raz(1)
