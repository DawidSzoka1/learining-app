"""Testy ukryte: porównanie z wersją przez wielokrotne usuwanie par, przypadki brzegowe, wydajność O(n)."""
import random

from rozwiazanie import nawiasy_poprawne
from testhelpers import w_czasie


def wzor(tekst):
    # Niezależna wersja: zostaw same nawiasy i usuwaj sąsiednie pary "()", "[]", "{}", aż nic się nie zmieni.
    s = "".join(z for z in tekst if z in "()[]{}")
    while True:
        krotszy = s.replace("()", "").replace("[]", "").replace("{}", "")
        if krotszy == s:
            return s == ""
        s = krotszy


def zbalansowany(rng, glebokosc):
    if glebokosc == 0 or rng.random() < 0.3:
        return rng.choice(["", "x", "ab"])
    o, z = rng.choice(["()", "[]", "{}"])
    return o + zbalansowany(rng, glebokosc - 1) + z + zbalansowany(rng, glebokosc - 1)


def test_losowe():
    rng = random.Random(50)
    for _ in range(3000):
        tekst = "".join(rng.choice("()[]{}x ") for _ in range(rng.randint(0, 12)))
        assert nawiasy_poprawne(tekst) is wzor(tekst), tekst


def test_losowe_zbalansowane_i_zepsute():
    rng = random.Random(51)
    for _ in range(1000):
        tekst = zbalansowany(rng, 4)
        assert nawiasy_poprawne(tekst) is True, tekst
        if tekst:
            i = rng.randrange(len(tekst))
            zepsuty = tekst[:i] + rng.choice("()[]{}") + tekst[i + 1 :]
            assert nawiasy_poprawne(zepsuty) is wzor(zepsuty), zepsuty


def test_brzegowe():
    assert nawiasy_poprawne("}") is False
    assert nawiasy_poprawne("{") is False
    assert nawiasy_poprawne("()[]{}") is True
    assert nawiasy_poprawne("([]{})") is True
    assert nawiasy_poprawne("(()") is False
    assert nawiasy_poprawne("())") is False
    assert nawiasy_poprawne("{[}]") is False
    assert nawiasy_poprawne("<>") is True  # tylko (), [] i {} są nawiasami w tym zadaniu


def test_wydajnosc():
    n = 500_000
    gleboko = "(" * n + ")" * n
    assert w_czasie(lambda: nawiasy_poprawne(gleboko), 2.0, "docelowo O(n)") is True
    obok = "[]" * n
    assert w_czasie(lambda: nawiasy_poprawne(obok), 2.0, "docelowo O(n)") is True
    zle = "{" * n + ")" + "}" * n
    assert w_czasie(lambda: nawiasy_poprawne(zle), 2.0, "docelowo O(n)") is False
