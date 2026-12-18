"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_porownaj_wersje():
    assert porownaj_wersje("1.2.10", "1.2.9") == 1
    assert porownaj_wersje("1.0", "1") == 0
    assert porownaj_wersje("0.9", "1") == -1
    assert porownaj_wersje("2.01", "2.1") == 0
    assert porownaj_wersje("1.0.0.1", "1") == 1
    assert porownaj_wersje("3", "10") == -1
