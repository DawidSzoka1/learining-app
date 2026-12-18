"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, z_poziomow


def test_wartosci_pietrami():
    assert wartosci_pietrami(z_poziomow([3, 9, 20, None, None, 15, 7])) == [[3], [9, 20], [15, 7]]
    assert wartosci_pietrami(z_poziomow([1, None, 2, 3])) == [[1], [2], [3]]
    assert wartosci_pietrami(z_poziomow([1])) == [[1]]
    assert wartosci_pietrami(z_poziomow([])) == []
    assert wartosci_pietrami(z_poziomow([1, 2, 3, 4, None, None, 5])) == [[1], [2, 3], [4, 5]]
    assert wartosci_pietrami(z_poziomow([0, 0, 0])) == [[0], [0, 0]]
