"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_scal_wyniki():
    assert scal_wyniki([[1, 4, 7], [2, 5], [3, 6, 9]]) == [1, 2, 3, 4, 5, 6, 7, 9]
    assert scal_wyniki([[1, 1], [1]]) == [1, 1, 1]
    assert scal_wyniki([[], [3]]) == [3]
    assert scal_wyniki([]) == []
    assert scal_wyniki([[], []]) == []
    assert scal_wyniki([[2, 4, 6]]) == [2, 4, 6]
    assert scal_wyniki([[5, 6], [1, 2], [3, 4]]) == [1, 2, 3, 4, 5, 6]
