"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_sumy_przedzialow():
    s = SumyPrzedzialow([5, 2, 7, 1, 3])
    assert s.suma(0, 4) == 18
    assert s.suma(1, 3) == 10
    s.zmien(2, 0)
    assert s.suma(1, 3) == 3
    assert s.suma(2, 2) == 0
    s.zmien(0, -4)
    assert s.suma(0, 0) == -4
    assert s.suma(0, 4) == 2
    jeden = SumyPrzedzialow([9])
    assert jeden.suma(0, 0) == 9
