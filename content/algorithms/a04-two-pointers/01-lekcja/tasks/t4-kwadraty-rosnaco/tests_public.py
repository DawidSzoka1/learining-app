"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_kwadraty_rosnaco():
    assert kwadraty_rosnaco([-4, -1, 0, 3, 10]) == [0, 1, 9, 16, 100]
    assert kwadraty_rosnaco([-3, -2]) == [4, 9]
    assert kwadraty_rosnaco([2, 5]) == [4, 25]
    assert kwadraty_rosnaco([-2, 2]) == [4, 4]
    assert kwadraty_rosnaco([]) == []
    assert kwadraty_rosnaco([-6]) == [36]
