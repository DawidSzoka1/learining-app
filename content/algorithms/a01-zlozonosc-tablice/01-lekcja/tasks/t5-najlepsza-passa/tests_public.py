"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najlepsza_passa():
    assert najlepsza_passa([2, -5, 3, 4, -1]) == 7
    assert najlepsza_passa([4, -1, 2, -7, 5]) == 5
    assert najlepsza_passa([-3, -1, -2]) == -1
    assert najlepsza_passa([]) == 0
    assert najlepsza_passa([6]) == 6
    assert najlepsza_passa([1, 2, 3]) == 6
