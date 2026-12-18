"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_skompresuj():
    assert skompresuj("aaabcc") == "a3bc2"
    assert skompresuj("abc") == "abc"
    assert skompresuj("z" * 12) == "z12"
    assert skompresuj("aA") == "aA"
    assert skompresuj("aabaa") == "a2ba2"
    assert skompresuj("") == ""
    assert skompresuj("q") == "q"
