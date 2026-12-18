"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_slownik_wzorcow():
    s = SlownikWzorcow()
    assert s.pasuje("a") is False
    s.dodaj("kot")
    s.dodaj("kit")
    s.dodaj("koza")
    assert s.pasuje("k.t") is True
    assert s.pasuje("...") is True
    assert s.pasuje("..") is False
    assert s.pasuje("ko.a") is True
    assert s.pasuje("k..") is True
    assert s.pasuje("p..") is False
    assert s.pasuje("kot.") is False
    assert s.pasuje("ko") is False
    assert s.pasuje("kot") is True
