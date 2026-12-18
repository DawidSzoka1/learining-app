"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najdluzsza_seria_z_tolerancja():
    historia = [True, True, False, True, True, False, True]
    assert najdluzsza_seria_z_tolerancja(historia, 1) == 5
    assert najdluzsza_seria_z_tolerancja(historia, 0) == 2
    assert najdluzsza_seria_z_tolerancja(historia, 2) == 7
    assert najdluzsza_seria_z_tolerancja([False, False, False], 2) == 2
    assert najdluzsza_seria_z_tolerancja([], 3) == 0
    assert najdluzsza_seria_z_tolerancja([False], 0) == 0
    assert najdluzsza_seria_z_tolerancja([True, True, True], 0) == 3
