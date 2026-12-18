"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_dobor_maszyn():
    assert sorted(dobor_maszyn([2, 3, 6, 7], 7)) == [[2, 2, 3], [7]]
    assert sorted(dobor_maszyn([2, 3, 5], 8)) == [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
    assert dobor_maszyn([2], 1) == []
    assert dobor_maszyn([4, 8], 0) == [[]]
    assert dobor_maszyn([], 3) == []
    assert dobor_maszyn([5], 5) == [[5]]
    assert sorted(dobor_maszyn([2, 1], 4)) == [[1, 1, 1, 1], [1, 1, 2], [2, 2]]
