"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, do_listy, z_listy


def test_odwroc():
    glowa = z_listy([1, 2, 3, 4])
    wezly = []
    w = glowa
    while w is not None:
        wezly.append(w)
        w = w.nastepny
    nowa = odwroc(glowa)
    assert do_listy(nowa) == [4, 3, 2, 1]
    w = nowa
    for stary in reversed(wezly):
        assert w is stary  # te same obiekty węzłów, a nie nowe
        w = w.nastepny
    assert do_listy(odwroc(z_listy([5]))) == [5]
    assert odwroc(None) is None
    assert do_listy(odwroc(z_listy([1, 2]))) == [2, 1]
