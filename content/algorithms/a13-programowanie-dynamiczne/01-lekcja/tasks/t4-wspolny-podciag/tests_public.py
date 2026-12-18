"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_dlugosc_wspolnej():
    assert dlugosc_wspolnej("abcde", "ace") == 3
    assert dlugosc_wspolnej(["import os", "x = 1", "print(x)"], ["x = 1", "y = 2", "print(x)"]) == 2
    assert dlugosc_wspolnej("abc", "def") == 0
    assert dlugosc_wspolnej("", "abc") == 0
    assert dlugosc_wspolnej("abc", "abc") == 3
    assert dlugosc_wspolnej("abc", "cba") == 1
    assert dlugosc_wspolnej("aggtab", "gxtxayb") == 4
    assert dlugosc_wspolnej([], []) == 0
