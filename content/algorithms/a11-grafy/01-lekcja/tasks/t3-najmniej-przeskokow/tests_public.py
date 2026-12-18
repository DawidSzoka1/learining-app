"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najmniej_przeskokow():
    polaczenia = [("a", "b"), ("b", "c"), ("c", "d"), ("a", "d"), ("d", "e")]
    assert najmniej_przeskokow(polaczenia, "a", "c") == 2
    assert najmniej_przeskokow(polaczenia, "a", "e") == 2
    assert najmniej_przeskokow(polaczenia, "a", "z") == -1
    assert najmniej_przeskokow(polaczenia, "a", "d") == 1
    assert najmniej_przeskokow(polaczenia, "b", "b") == 0
    assert najmniej_przeskokow([], "a", "a") == 0
    assert najmniej_przeskokow([("a", "b"), ("c", "d")], "a", "d") == -1
    assert najmniej_przeskokow([("a", "b"), ("b", "c"), ("c", "d"), ("d", "e")], "e", "a") == 4
