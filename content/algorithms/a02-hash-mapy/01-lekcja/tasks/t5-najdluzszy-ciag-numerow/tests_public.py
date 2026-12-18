"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_najdluzszy_ciag_numerow():
    assert najdluzszy_ciag_numerow([7, 3, 9, 4, 5, 20]) == 3
    assert najdluzszy_ciag_numerow([10, 11, 11, 12]) == 3
    assert najdluzszy_ciag_numerow([5, -1, 0, 1]) == 3
    assert najdluzszy_ciag_numerow([]) == 0
    assert najdluzszy_ciag_numerow([42]) == 1
    assert najdluzszy_ciag_numerow([8, 8, 8]) == 1
