"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, do_listy, z_listy


def test_usun_wartosc():
    assert do_listy(usun_wartosc(z_listy([1, 2, 3, 2, 4]), 2)) == [1, 3, 4]
    assert do_listy(usun_wartosc(z_listy([7, 7, 1]), 7)) == [1]
    assert usun_wartosc(z_listy([5, 5, 5]), 5) is None
    assert usun_wartosc(None, 3) is None
    assert do_listy(usun_wartosc(z_listy([1, 2, 3]), 9)) == [1, 2, 3]
    assert do_listy(usun_wartosc(z_listy([1, 2, 2]), 2)) == [1]
    assert do_listy(usun_wartosc(z_listy([0, -1, 0]), 0)) == [-1]
