"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, z_poziomow


def test_czy_drzewo_wyszukiwania():
    assert czy_drzewo_wyszukiwania(z_poziomow([2, 1, 3])) is True
    assert czy_drzewo_wyszukiwania(z_poziomow([5, 1, 4, None, None, 3, 6])) is False
    assert czy_drzewo_wyszukiwania(z_poziomow([5, 4, 6, None, None, 3, 7])) is False
    assert czy_drzewo_wyszukiwania(z_poziomow([2, 2])) is False
    assert czy_drzewo_wyszukiwania(z_poziomow([])) is True
    assert czy_drzewo_wyszukiwania(z_poziomow([1])) is True
    assert czy_drzewo_wyszukiwania(z_poziomow([10, 5, 15, 2, 7, 12, 20])) is True
    assert czy_drzewo_wyszukiwania(z_poziomow([10, 5, 15, 2, 11])) is False
    assert czy_drzewo_wyszukiwania(z_poziomow([0, -1])) is True
