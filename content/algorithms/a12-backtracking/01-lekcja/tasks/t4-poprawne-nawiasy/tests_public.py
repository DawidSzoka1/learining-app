"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def _czy_sparowane(napis):
    otwarte = 0
    for znak in napis:
        otwarte += 1 if znak == '(' else -1
        if otwarte < 0:
            return False
    return otwarte == 0


def test_poprawne_nawiasy():
    assert poprawne_nawiasy(1) == ["()"]
    assert sorted(poprawne_nawiasy(2)) == ["(())", "()()"]
    assert sorted(poprawne_nawiasy(3)) == ["((()))", "(()())", "(())()", "()(())", "()()()"]
    assert poprawne_nawiasy(0) == [""]
    wynik = poprawne_nawiasy(5)
    assert len(wynik) == 42 and len(set(wynik)) == 42
    assert all(len(napis) == 10 and _czy_sparowane(napis) for napis in wynik)
