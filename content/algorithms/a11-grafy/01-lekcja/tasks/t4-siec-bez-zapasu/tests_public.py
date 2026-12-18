"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_siec_bez_zapasu():
    assert siec_bez_zapasu(5, [(0, 1), (0, 2), (0, 3), (1, 4)]) is True
    assert siec_bez_zapasu(5, [(0, 1), (1, 2), (2, 3), (1, 3), (1, 4)]) is False
    assert siec_bez_zapasu(4, [(0, 1), (2, 3)]) is False
    assert siec_bez_zapasu(1, []) is True
    assert siec_bez_zapasu(2, []) is False
    assert siec_bez_zapasu(4, [(0, 1), (1, 2), (2, 0)]) is False
    assert siec_bez_zapasu(3, [(2, 1), (1, 0)]) is True
