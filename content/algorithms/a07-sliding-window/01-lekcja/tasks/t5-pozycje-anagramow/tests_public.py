"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_pozycje_anagramow():
    assert pozycje_anagramow("cbaebabacd", "abc") == [0, 6]
    assert pozycje_anagramow("abab", "ab") == [0, 1, 2]
    assert pozycje_anagramow("aab", "aba") == [0]
    assert pozycje_anagramow("ab", "abc") == []
    assert pozycje_anagramow("", "a") == []
    assert pozycje_anagramow("aaaa", "a") == [0, 1, 2, 3]
    assert pozycje_anagramow("Ab", "ab") == []
    assert pozycje_anagramow("abcabc", "aab") == []
