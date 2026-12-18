"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_przyklad_z_tresci():
    lim = Limiter(3, 1)
    czasy = [0, 0, 0, 0, 1, 1, 2.5, 2.5, 10, 10, 10, 10]
    oczekiwane = [True, True, True, False, True, False, True, False, True, True, True, False]
    assert [lim.pozwol("a", t) for t in czasy] == oczekiwane
    assert lim.pozwol("b", 10) is True


def test_klienci_sa_niezalezni():
    lim = Limiter(1, 1)
    assert lim.pozwol("x", 5) is True
    assert lim.pozwol("x", 5) is False
    assert lim.pozwol("y", 5) is True
