"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_koszt_scalania():
    assert koszt_scalania([4, 3, 2, 6]) == 29
    assert koszt_scalania([1, 2]) == 3
    assert koszt_scalania([5]) == 0
    assert koszt_scalania([]) == 0
    assert koszt_scalania([1, 1, 1, 1]) == 8
    assert koszt_scalania([10, 20, 30]) == 90
