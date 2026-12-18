"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_grupuj_anagramy():
    assert grupuj_anagramy(["kot", "tok", "ala", "kto", "laa"]) == [["kot", "tok", "kto"], ["ala", "laa"]]
    assert grupuj_anagramy(["a"]) == [["a"]]
    assert grupuj_anagramy([]) == []
    assert grupuj_anagramy(["ab", "cd", "ba"]) == [["ab", "ba"], ["cd"]]
