"""Testy publiczne (przykłady z treści)."""

from rozwiazanie import *  # noqa: F403

LOGI = [
    (0, "/login", 200, 120),
    (1, "/api/items", 200, 40),
    (1, "/api/items", 500, 900),
    (3, "/login", 200, 80),
    (4, "/api/items", 200, 60),
    (10, "/health", 200, 5),
    (11, "/api/items", 503, 1000),
    (12, "/login", 401, 30),
]


def test_top_endpointy():
    assert top_endpointy(LOGI, 2) == [("/api/items", 4), ("/login", 3)]
    assert top_endpointy(LOGI, 5) == [("/api/items", 4), ("/login", 3), ("/health", 1)]
    # remis: alfabetycznie
    assert top_endpointy([(0, "/b", 200, 1), (1, "/a", 200, 1)], 1) == [("/a", 1)]


def test_szczyt_ruchu():
    assert szczyt_ruchu(LOGI, 5) == (5, 0)
    assert szczyt_ruchu(LOGI, 1) == (2, 1)
    assert szczyt_ruchu(LOGI, 3) == (3, 0)
    assert szczyt_ruchu([(7, "/x", 200, 1)], 1) == (1, 7)


def test_percentyle():
    assert percentyle(LOGI, 50) == {"/login": 80, "/api/items": 60, "/health": 5}
    assert percentyle(LOGI, 75) == {"/login": 120, "/api/items": 900, "/health": 5}
    assert percentyle(LOGI, 100) == {"/login": 120, "/api/items": 1000, "/health": 5}


def test_bledy_w_przedzialach():
    assert bledy_w_przedzialach(LOGI, [(0, 100), (2, 10), (1, 1), (11, 11)]) == [2, 0, 1, 1]
    assert bledy_w_przedzialach(LOGI, []) == []
