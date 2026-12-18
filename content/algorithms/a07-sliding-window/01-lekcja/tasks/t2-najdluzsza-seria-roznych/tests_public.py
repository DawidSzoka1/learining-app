"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najdluzsza_seria_roznych():
    assert najdluzsza_seria_roznych([1, 2, 3, 1, 2, 4]) == 4
    assert najdluzsza_seria_roznych([5, 5, 5]) == 1
    assert najdluzsza_seria_roznych([1, 2, 2, 1, 3]) == 3
    assert najdluzsza_seria_roznych([]) == 0
    assert najdluzsza_seria_roznych([9]) == 1
    assert najdluzsza_seria_roznych([1, 2, 3, 4]) == 4
    assert najdluzsza_seria_roznych([7, 3, 4, 7, 5, 3]) == 4
