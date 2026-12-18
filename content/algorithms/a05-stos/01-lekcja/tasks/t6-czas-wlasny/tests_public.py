"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_czas_wlasny():
    assert czas_wlasny([("a", "start", 0), ("b", "start", 2), ("b", "koniec", 5), ("a", "koniec", 6)]) == {"a": 3, "b": 3}
    assert czas_wlasny([("a", "start", 0), ("a", "start", 1), ("a", "koniec", 3), ("a", "koniec", 4)]) == {"a": 4}
    logi = [
        ("main", "start", 0),
        ("db", "start", 1),
        ("db", "koniec", 4),
        ("render", "start", 4),
        ("db", "start", 5),
        ("db", "koniec", 7),
        ("render", "koniec", 9),
        ("main", "koniec", 10),
    ]
    assert czas_wlasny(logi) == {"main": 2, "db": 5, "render": 3}
    assert czas_wlasny([("x", "start", 3), ("x", "koniec", 3)]) == {"x": 0}
    assert czas_wlasny([("x", "start", 0), ("x", "koniec", 2), ("y", "start", 2), ("y", "koniec", 7)]) == {"x": 2, "y": 5}
    assert czas_wlasny([]) == {}
