"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, z_poziomow


def test_liczba_poziomow():
    assert liczba_poziomow(z_poziomow([3, 9, 20, None, None, 15, 7])) == 3
    assert liczba_poziomow(z_poziomow([1, None, 2])) == 2
    assert liczba_poziomow(z_poziomow([])) == 0
    assert liczba_poziomow(z_poziomow([1])) == 1
    assert liczba_poziomow(z_poziomow([1, 2, None, 3, None, 4])) == 4
    assert liczba_poziomow(z_poziomow([0, 0, 0])) == 2
