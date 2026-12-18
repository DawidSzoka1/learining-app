"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, z_poziomow


def test_wspolny_przelozony():
    drzewo = z_poziomow([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4])
    assert wspolny_przelozony(drzewo, 5, 1) == 3
    assert wspolny_przelozony(drzewo, 5, 4) == 5
    assert wspolny_przelozony(drzewo, 7, 4) == 2
    assert wspolny_przelozony(drzewo, 5, 99) is None
    assert wspolny_przelozony(drzewo, 6, 6) == 6
    assert wspolny_przelozony(drzewo, 4, 0) == 3
    assert wspolny_przelozony(drzewo, 8, 0) == 1
    assert wspolny_przelozony(z_poziomow([]), 1, 2) is None
    assert wspolny_przelozony(z_poziomow([1]), 1, 1) == 1
