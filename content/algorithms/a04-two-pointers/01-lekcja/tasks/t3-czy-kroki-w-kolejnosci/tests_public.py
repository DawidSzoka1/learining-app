"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_czy_kroki_w_kolejnosci():
    log = ["login", "view", "pay", "logout"]
    assert czy_kroki_w_kolejnosci(["login", "pay"], log) is True
    assert czy_kroki_w_kolejnosci(["pay", "login"], log) is False
    assert czy_kroki_w_kolejnosci(["view", "view"], log) is False
    assert czy_kroki_w_kolejnosci([], log) is True
    assert czy_kroki_w_kolejnosci(["login"], []) is False
    assert czy_kroki_w_kolejnosci([], []) is True
    assert czy_kroki_w_kolejnosci(log, log) is True
    assert czy_kroki_w_kolejnosci(["a", "a"], ["a", "b", "a"]) is True
