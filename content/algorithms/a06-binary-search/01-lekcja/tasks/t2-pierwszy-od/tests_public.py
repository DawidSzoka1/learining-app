"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_pierwszy_od():
    assert pierwszy_od([10, 20, 20, 30], 20) == 1
    assert pierwszy_od([10, 20, 20, 30], 25) == 3
    assert pierwszy_od([10, 20, 20, 30], 31) == 4
    assert pierwszy_od([], 3) == 0
    assert pierwszy_od([10, 20, 20, 30], 5) == 0
    assert pierwszy_od([5, 5, 5, 5, 5], 5) == 0
    assert pierwszy_od([5, 5, 5, 5, 5], 6) == 5
