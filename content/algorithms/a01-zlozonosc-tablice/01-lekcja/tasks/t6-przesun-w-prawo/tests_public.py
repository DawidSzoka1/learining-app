"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_przesun_w_prawo():
    lista = [1, 2, 3, 4, 5]
    assert przesun_w_prawo(lista, 2) is None and lista == [4, 5, 1, 2, 3]
    lista = [1, 2, 3]
    przesun_w_prawo(lista, 4)
    assert lista == [3, 1, 2]
    lista = [7]
    przesun_w_prawo(lista, 3)
    assert lista == [7]
    lista = [1, 2, 3, 4]
    przesun_w_prawo(lista, 0)
    assert lista == [1, 2, 3, 4]
    lista = []
    przesun_w_prawo(lista, 5)
    assert lista == []
    lista = [1, 1, 2, 2]
    przesun_w_prawo(lista, 4)
    assert lista == [1, 1, 2, 2]
