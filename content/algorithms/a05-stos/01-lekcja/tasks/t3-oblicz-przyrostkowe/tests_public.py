"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_oblicz_przyrostkowe():
    assert oblicz_przyrostkowe(["2", "3", "+", "4", "*"]) == 20
    assert oblicz_przyrostkowe(["5", "1", "2", "+", "-"]) == 2
    assert oblicz_przyrostkowe(["7"]) == 7
    assert oblicz_przyrostkowe(["10", "2", "-"]) == 8
    assert oblicz_przyrostkowe(["7", "-2", "/"]) == -3
    assert oblicz_przyrostkowe(["-3", "4", "*"]) == -12
    assert oblicz_przyrostkowe(["4", "13", "5", "/", "+"]) == 6
