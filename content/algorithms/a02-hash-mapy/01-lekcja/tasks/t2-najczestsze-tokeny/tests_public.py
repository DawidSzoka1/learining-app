"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najczestsze_tokeny():
    assert najczestsze_tokeny("the cat and the dog and the bird", 2) == ["the", "and"]
    assert najczestsze_tokeny("b a b a c", 2) == ["a", "b"]
    assert najczestsze_tokeny("Ala ala ALA kot", 1) == ["ala"]
    assert najczestsze_tokeny("x y", 5) == ["x", "y"]
    assert najczestsze_tokeny("", 3) == []
