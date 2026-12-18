"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, z_poziomow


def test_najdluzsza_trasa():
    assert najdluzsza_trasa(z_poziomow([1, 2, 3, 4, 5])) == 3
    assert najdluzsza_trasa(z_poziomow([1, 2])) == 1
    assert najdluzsza_trasa(z_poziomow([1, 2, None, 3, 4, 5, None, None, 6])) == 4
    assert najdluzsza_trasa(z_poziomow([])) == 0
    assert najdluzsza_trasa(z_poziomow([1])) == 0
    assert najdluzsza_trasa(z_poziomow([1, 2, None, 3, None, 4])) == 3
