"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_rejestr():
    r = Rejestr()
    assert r.minimum() is None
    assert r.ostatni() is None
    assert r.usun_ostatni() is None
    r.dodaj(5)
    r.dodaj(3)
    r.dodaj(8)
    assert r.minimum() == 3
    assert r.ostatni() == 8
    assert r.usun_ostatni() == 8
    assert r.usun_ostatni() == 3
    assert r.minimum() == 5
    r.dodaj(2)
    r.dodaj(2)
    r.dodaj(-1)
    assert r.minimum() == -1
    assert r.usun_ostatni() == -1
    assert r.usun_ostatni() == 2
    assert r.minimum() == 2
    assert r.usun_ostatni() == 2
    assert r.minimum() == 5
    assert r.usun_ostatni() == 5
    assert r.minimum() is None
