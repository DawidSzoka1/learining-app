"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, do_listy, z_listy


def test_srodkowy():
    assert srodkowy(z_listy([1, 2, 3, 4, 5])) == 3
    assert srodkowy(z_listy([1, 2, 3, 4])) == 3
    assert srodkowy(z_listy([10, 20])) == 20
    assert srodkowy(None) is None
    assert srodkowy(z_listy([7])) == 7
    assert srodkowy(z_listy([0, 0, 0])) == 0
