"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_mediany_na_biezaco():
    assert mediany_na_biezaco([5, 2, 8, 1]) == [5.0, 3.5, 5.0, 3.5]
    assert mediany_na_biezaco([10, 20, 30]) == [10.0, 15.0, 20.0]
    assert mediany_na_biezaco([3]) == [3.0]
    assert mediany_na_biezaco([]) == []
    assert mediany_na_biezaco([1, 1, 1]) == [1.0, 1.0, 1.0]
    assert mediany_na_biezaco([5, 4, 3, 2, 1]) == [5.0, 4.5, 4.0, 3.5, 3.0]
    assert mediany_na_biezaco([-2, 4, -6, 8]) == [-2.0, 1.0, -2.0, 1.0]
