"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, do_listy, z_listy


def test_scal_posortowane():
    assert do_listy(scal_posortowane(z_listy([1, 4, 9]), z_listy([2, 3, 10, 11]))) == [1, 2, 3, 4, 9, 10, 11]
    assert do_listy(scal_posortowane(z_listy([1, 2]), z_listy([1, 2]))) == [1, 1, 2, 2]
    assert do_listy(scal_posortowane(None, z_listy([5, 6]))) == [5, 6]
    assert do_listy(scal_posortowane(z_listy([5, 6]), None)) == [5, 6]
    assert scal_posortowane(None, None) is None
    assert do_listy(scal_posortowane(z_listy([-3, 0]), z_listy([-5, 8]))) == [-5, -3, 0, 8]
