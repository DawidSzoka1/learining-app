"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_znajdz_slowa():
    plansza = [["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]]
    assert znajdz_slowa(plansza, ["oath", "pea", "eat", "rain"]) == ["eat", "oath"]
    assert znajdz_slowa([["a", "b"], ["c", "d"]], ["abcb", "abdc", "ab", "ac", "ad"]) == ["ab", "abdc", "ac"]
    assert znajdz_slowa([["a"]], ["a", "aa", "a"]) == ["a"]
    assert znajdz_slowa([["a", "a"]], ["aaa", "aa"]) == ["aa"]
    assert znajdz_slowa([["x"]], []) == []
