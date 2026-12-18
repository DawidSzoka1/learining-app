"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_lokalny_szczyt():
    def czy_szczyt(odczyty, i):
        lewy = odczyty[i - 1] if i > 0 else float("-inf")
        prawy = odczyty[i + 1] if i + 1 < len(odczyty) else float("-inf")
        return odczyty[i] > lewy and odczyty[i] > prawy

    assert lokalny_szczyt([1, 3, 2]) == 1
    assert lokalny_szczyt([1, 2, 3, 4]) == 3
    assert lokalny_szczyt([5, 1, 4, 2]) in (0, 2)
    assert lokalny_szczyt([7]) == 0
    assert lokalny_szczyt([4, 3, 2, 1]) == 0
    for odczyty in ([1, 5, 2, 6, 3, 7, 4], [-3, -1, -2, 0, -5], [2, 1, 2, 1, 2, 1, 2]):
        i = lokalny_szczyt(odczyty)
        assert 0 <= i < len(odczyty) and czy_szczyt(odczyty, i)
