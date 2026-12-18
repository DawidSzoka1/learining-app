"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_do_wiekszego():
    assert do_wiekszego([30, 20, 25, 40, 10]) == [3, 1, 1, 0, 0]
    assert do_wiekszego([1, 2, 3]) == [1, 1, 0]
    assert do_wiekszego([5, 5, 6]) == [2, 1, 0]
    assert do_wiekszego([]) == []
    assert do_wiekszego([7]) == [0]
    assert do_wiekszego([-3, -5, -1]) == [2, 1, 0]
    n = 100_000
    duzo = list(range(n, 0, -1)) + [n + 1]
    assert do_wiekszego(duzo) == [n - i for i in range(n)] + [0]
