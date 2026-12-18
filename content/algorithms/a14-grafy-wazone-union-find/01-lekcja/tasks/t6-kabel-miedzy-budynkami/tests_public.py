"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_min_dlugosc_kabla():
    assert min_dlugosc_kabla([(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]) == 20
    assert min_dlugosc_kabla([(3, 12), (-2, 5), (-4, 1)]) == 18
    assert min_dlugosc_kabla([(0, 0)]) == 0
    assert min_dlugosc_kabla([(0, 0), (1, 1)]) == 2
    assert min_dlugosc_kabla([(0, 0), (1, 0), (2, 0), (3, 0)]) == 3
    assert min_dlugosc_kabla([(0, 0), (0, 5), (5, 0), (5, 5)]) == 15
    assert min_dlugosc_kabla([(-5, -5), (5, 5)]) == 20
