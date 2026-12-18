"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_scal_logi():
    assert scal_logi([1, 4, 9], [2, 3, 10]) == [1, 2, 3, 4, 9, 10]
    assert scal_logi([], [5, 6]) == [5, 6]
    assert scal_logi([1, 1], [1]) == [1, 1, 1]
    assert scal_logi([], []) == []
    assert scal_logi([7], []) == [7]
    assert scal_logi([-5, 0, 8, 9, 12], [-7, 8]) == [-7, -5, 0, 8, 8, 9, 12]
    a, b = [1, 3], [2]
    scal_logi(a, b)
    assert a == [1, 3] and b == [2]
