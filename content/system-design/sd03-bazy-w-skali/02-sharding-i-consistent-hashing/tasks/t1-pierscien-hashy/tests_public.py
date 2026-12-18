"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_przyklad_z_tresci():
    p = Pierscien(repliki=3)
    assert p.wezel_dla("user:1") is None
    for w in ["A", "B", "C"]:
        p.dodaj(w)
    assert p.wezel_dla("koszyk:77") == "B"
    assert p.wezel_dla("user:4") == "A"
    assert p.wezel_dla("user:2") == "C"
    assert p.wezel_dla("user:1") == "A"
    assert p.wezel_dla("user:3") == "C"


def test_usuniecie_wezla():
    p = Pierscien(repliki=3)
    for w in ["A", "B", "C"]:
        p.dodaj(w)
    p.usun("B")
    assert p.wezel_dla("koszyk:77") == "A"
    assert p.wezel_dla("user:4") == "A"
    assert p.wezel_dla("user:2") == "C"
    p.usun("nie-ma-mnie")
    p.dodaj("A")
    assert p.wezel_dla("user:3") == "C"
