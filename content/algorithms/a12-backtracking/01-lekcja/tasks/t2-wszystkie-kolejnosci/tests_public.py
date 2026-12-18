"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_wszystkie_kolejnosci():
    assert sorted(wszystkie_kolejnosci([1, 2, 3])) == [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1],
                                                       [3, 1, 2], [3, 2, 1]]
    assert sorted(wszystkie_kolejnosci(["b", "a"])) == [["a", "b"], ["b", "a"]]
    assert wszystkie_kolejnosci(["a"]) == [["a"]]
    assert wszystkie_kolejnosci([]) == [[]]
    elementy = [3, 1, 2]
    wszystkie_kolejnosci(elementy)
    assert elementy == [3, 1, 2]
    wynik = wszystkie_kolejnosci(list(range(6)))
    assert len(wynik) == 720 and len(set(map(tuple, wynik))) == 720
