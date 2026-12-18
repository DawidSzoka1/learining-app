"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_podpowiadacz():
    p = Podpowiadacz(["status", "stash", "start", "show", "stage", "switch", "stash"])
    assert p.podpowiedz("st") == ["stage", "start", "stash"]
    assert p.podpowiedz("sta") == ["stage", "start", "stash"]
    assert p.podpowiedz("stat") == ["status"]
    assert p.podpowiedz("sh") == ["show"]
    assert p.podpowiedz("x") == []
    assert p.podpowiedz("") == ["show", "stage", "start"]
    assert p.podpowiedz("status") == ["status"]
    assert p.podpowiedz("statusy") == []
