"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_ilu_workerow():
    assert ilu_workerow([(0, 30), (5, 10), (15, 20)]) == 2
    assert ilu_workerow([(1, 5), (5, 9)]) == 1
    assert ilu_workerow([(1, 10), (2, 9), (3, 8)]) == 3
    assert ilu_workerow([]) == 0
    assert ilu_workerow([(1, 2)]) == 1
    assert ilu_workerow([(15, 20), (0, 30), (5, 10)]) == 2
    assert ilu_workerow([(1, 4), (2, 5), (4, 6), (5, 7)]) == 2
    assert ilu_workerow([(3, 6), (3, 6), (3, 6)]) == 3
