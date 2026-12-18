"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najkrotszy_fragment():
    assert najkrotszy_fragment([2, 3, 1, 2, 4, 3], 7) == 2
    assert najkrotszy_fragment([1, 4, 4], 4) == 1
    assert najkrotszy_fragment([1, 1, 1], 5) == 0
    assert najkrotszy_fragment([], 1) == 0
    assert najkrotszy_fragment([1, 1, 1], 3) == 3
    assert najkrotszy_fragment([5], 5) == 1
    assert najkrotszy_fragment([1, 2, 3, 4, 5], 11) == 3
