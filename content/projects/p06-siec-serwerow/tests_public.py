"""Testy publiczne (przykłady z treści)."""

from rozwiazanie import *  # noqa: F403

LACZA = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 5), (2, 3, 8), (3, 4, 3), (4, 0, 20)]


def test_opoznienia():
    assert opoznienia(6, LACZA, 0) == [0, 3, 1, 8, 11, -1]
    assert opoznienia(6, LACZA, 5) == [-1, -1, -1, -1, -1, 0]


def test_trasa():
    assert trasa(6, LACZA, 0, 4) == (11, [0, 2, 1, 3, 4])
    assert trasa(6, LACZA, 0, 5) is None
    assert trasa(6, LACZA, 3, 3) == (0, [3])


def test_skladowe_po_awariach():
    assert skladowe_po_awariach(6, LACZA, [4, 3, 5]) == [2, 2, 3]
    assert skladowe_po_awariach(6, LACZA, []) == []


def test_koszt_szkieletu():
    assert koszt_szkieletu(6, LACZA) == -1
    assert koszt_szkieletu(5, LACZA) == 11
    assert koszt_szkieletu(1, []) == 0
