"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_czy_sie_widza():
    polaczenia = [("a", "b"), ("b", "c"), ("d", "e")]
    assert czy_sie_widza(polaczenia, "a", "c") is True
    assert czy_sie_widza(polaczenia, "a", "e") is False
    assert czy_sie_widza(polaczenia, "x", "x") is True
    assert czy_sie_widza(polaczenia, "c", "a") is True
    assert czy_sie_widza([], "a", "b") is False
    assert czy_sie_widza([("a", "b"), ("b", "c"), ("c", "a"), ("d", "e")], "a", "d") is False
    assert czy_sie_widza([("a", "b"), ("b", "c"), ("c", "a"), ("c", "d")], "a", "d") is True
