"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_obsluz_kolejke():
    assert obsluz_kolejke([("dodaj", "backup", 5), ("dodaj", "alert", 1), ("pobierz",),
                           ("dodaj", "raport", 5), ("pobierz",), ("pobierz",),
                           ("pobierz",)]) == ["alert", "backup", "raport", None]
    assert obsluz_kolejke([("dodaj", "zeta", 2), ("dodaj", "alfa", 2), ("pobierz",)]) == ["zeta"]
    assert obsluz_kolejke([("pobierz",)]) == [None]
    assert obsluz_kolejke([]) == []
    assert obsluz_kolejke([("dodaj", "a", 3), ("dodaj", "b", 3)]) == []
    assert obsluz_kolejke([("dodaj", "c", 3), ("dodaj", "b", 2), ("dodaj", "a", 3), ("dodaj", "d", 1),
                           ("pobierz",), ("pobierz",), ("pobierz",), ("pobierz",)]) == ["d", "b", "c", "a"]
    assert obsluz_kolejke([("dodaj", "x", 1), ("pobierz",), ("pobierz",), ("dodaj", "x", 1),
                           ("pobierz",)]) == ["x", None, "x"]
