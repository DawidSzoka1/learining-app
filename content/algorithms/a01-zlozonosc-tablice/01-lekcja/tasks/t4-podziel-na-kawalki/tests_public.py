"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_podziel_na_kawalki():
    assert podziel_na_kawalki([1, 2, 3, 4, 5, 6, 7], 3, 1) == [[1, 2, 3], [3, 4, 5], [5, 6, 7]]
    assert podziel_na_kawalki([1, 2, 3, 4, 5, 6], 3, 1) == [[1, 2, 3], [3, 4, 5], [5, 6]]
    assert podziel_na_kawalki([1, 2, 3, 4, 5, 6], 4, 2) == [[1, 2, 3, 4], [3, 4, 5, 6]]
    assert podziel_na_kawalki([1, 2], 3, 1) == [[1, 2]]
    assert podziel_na_kawalki([1, 2, 3, 4], 2, 0) == [[1, 2], [3, 4]]
    assert podziel_na_kawalki([], 3, 1) == []
