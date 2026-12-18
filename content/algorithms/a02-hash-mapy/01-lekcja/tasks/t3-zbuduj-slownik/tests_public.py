"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_slownik_i_kodowanie():
    slownik = zbuduj_slownik(["ala ma kota", "kot ma ale"])
    assert slownik == {"ala": 0, "ma": 1, "kota": 2, "kot": 3, "ale": 4}
    assert zakoduj("ala ma psa", slownik) == [0, 1, -1]
    assert zakoduj("", slownik) == []
    assert zbuduj_slownik([]) == {}
    assert zbuduj_slownik(["a a a"]) == {"a": 0}
