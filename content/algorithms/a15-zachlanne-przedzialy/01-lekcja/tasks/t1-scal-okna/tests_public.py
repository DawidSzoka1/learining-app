"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_scal_okna():
    assert scal_okna([(1, 3), (2, 6), (8, 10), (15, 18)]) == [(1, 6), (8, 10), (15, 18)]
    assert scal_okna([(1, 4), (4, 5)]) == [(1, 5)]
    assert scal_okna([(1, 10), (2, 3), (4, 5)]) == [(1, 10)]
    assert scal_okna([(5, 6), (1, 2)]) == [(1, 2), (5, 6)]
    assert scal_okna([(1, 2), (3, 4)]) == [(1, 2), (3, 4)]
    assert scal_okna([(7, 7)]) == [(7, 7)]
    assert scal_okna([]) == []
