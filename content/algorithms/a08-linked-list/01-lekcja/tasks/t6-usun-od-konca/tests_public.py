"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, do_listy, z_listy


def test_usun_od_konca():
    assert do_listy(usun_od_konca(z_listy([1, 2, 3, 4, 5]), 2)) == [1, 2, 3, 5]
    assert do_listy(usun_od_konca(z_listy([1, 2, 3]), 1)) == [1, 2]
    assert do_listy(usun_od_konca(z_listy([1, 2, 3]), 3)) == [2, 3]
    assert do_listy(usun_od_konca(z_listy([1, 2, 3]), 4)) == [1, 2, 3]
    assert do_listy(usun_od_konca(z_listy([1, 2, 3]), 0)) == [1, 2, 3]
    assert do_listy(usun_od_konca(z_listy([9]), 1)) == []
    assert usun_od_konca(None, 1) is None
