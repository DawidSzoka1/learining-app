"""Testy publiczne (przykład z treści)."""

from rozwiazanie import *  # noqa: F403


def test_przyklad():
    c = Cache(100)
    assert c.put("a", "A", 40, 0) is True
    assert c.put("b", "B", 30, 1, ttl=5) is True  # wygasa w chwili 6
    assert c.put("c", "C", 20, 2) is True
    assert c.get("a", 3) == "A"  # kolejność użycia: b, c, a
    assert c.put("d", "D", 25, 4) is True  # 115 > 100: wylatuje b
    assert c.get("b", 4) is None
    assert c.liczba(4) == 3
    assert c.zajete(4) == 85
    assert c.put("e", "E", 10, 5, ttl=2) is True  # wygasa w chwili 7
    assert c.zajete(6) == 95
    assert c.zajete(7) == 85
    assert c.get("e", 7) is None
    assert c.put("a", "A2", 70, 8) is True  # nadpisanie: 45 + 70 = 115, wylatuje c
    assert c.get("c", 8) is None
    assert c.get("a", 8) == "A2"
    assert c.put("x", "X", 101, 9) is False
    assert c.liczba(9) == 2
    assert c.usun("d", 9) is True
    assert c.usun("d", 9) is False
    assert c.zajete(9) == 70
    assert c.put("a", "duze", 500, 10) is False  # za duży: stara wersja też znika
    assert c.liczba(10) == 0
