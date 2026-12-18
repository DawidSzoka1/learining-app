"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_ile_sposobow():
    assert ile_sposobow(4, [1, 2]) == 5
    assert ile_sposobow(5, [2]) == 0
    assert ile_sposobow(4, [1, 3, 4]) == 4
    assert ile_sposobow(0, [1, 2]) == 1
    assert ile_sposobow(1, [1, 2]) == 1
    assert ile_sposobow(1, [2, 3]) == 0
    assert ile_sposobow(10, [1, 2]) == 89
    assert ile_sposobow(6, [2, 1]) == 13
