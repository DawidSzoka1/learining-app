"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_zestawy_flag():
    assert sorted(zestawy_flag(["a", "b"])) == [[], ["a"], ["a", "b"], ["b"]]
    assert sorted(zestawy_flag(["x"])) == [[], ["x"]]
    assert zestawy_flag([]) == [[]]
    assert sorted(zestawy_flag(["beta", "cache", "dark"])) == [
        [], ["beta"], ["beta", "cache"], ["beta", "cache", "dark"], ["beta", "dark"],
        ["cache"], ["cache", "dark"], ["dark"]]
    assert sorted(zestawy_flag(["b", "a"])) == [[], ["a"], ["b"], ["b", "a"]]
    wynik = zestawy_flag(list("abcdefghij"))
    assert len(wynik) == 1024 and len(set(map(tuple, wynik))) == 1024
