"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_ile_sal():
    assert ile_sal([(0, 30), (5, 10), (15, 20)]) == 2
    assert ile_sal([(7, 10), (2, 4)]) == 1
    assert ile_sal([(1, 5), (5, 10), (10, 15)]) == 1
    assert ile_sal([(1, 10), (2, 9), (3, 8)]) == 3
    assert ile_sal([(1, 3), (1, 3)]) == 2
    assert ile_sal([]) == 0
