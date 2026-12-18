"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, z_poziomow


def test_sciezki_decyzji():
    assert sciezki_decyzji(z_poziomow([1, 2, 3, None, 5])) == [[1, 2, 5], [1, 3]]
    assert sciezki_decyzji(z_poziomow([5, 4, 8, 11, None, 13, 4])) == [[5, 4, 11], [5, 8, 13], [5, 8, 4]]
    assert sciezki_decyzji(z_poziomow([7])) == [[7]]
    assert sciezki_decyzji(z_poziomow([])) == []
    assert sciezki_decyzji(z_poziomow([1, 2, None, 3])) == [[1, 2, 3]]
    assert sciezki_decyzji(z_poziomow([1, 1, 1])) == [[1, 1], [1, 1]]
