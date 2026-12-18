"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_pierwszy_zepsuty():
    assert pierwszy_zepsuty(6, lambda i: i >= 4) == 4
    assert pierwszy_zepsuty(6, lambda i: True) == 0
    assert pierwszy_zepsuty(6, lambda i: False) == -1
    assert pierwszy_zepsuty(0, lambda i: True) == -1
    assert pierwszy_zepsuty(1, lambda i: True) == 0
    wywolania = []

    def czy_zepsute(i):
        assert 0 <= i < 1_000_000
        wywolania.append(i)
        return i >= 765_432

    assert pierwszy_zepsuty(1_000_000, czy_zepsute) == 765_432
    assert len(wywolania) <= 25
