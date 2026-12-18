"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_usun_duplikaty():
    lista = [1, 1, 2, 3, 3, 3]
    k = usun_duplikaty(lista)
    assert k == 3 and lista[:k] == [1, 2, 3]
    lista = [4]
    k = usun_duplikaty(lista)
    assert k == 1 and lista[:k] == [4]
    lista = []
    assert usun_duplikaty(lista) == 0
    lista = [2, 2, 2]
    k = usun_duplikaty(lista)
    assert k == 1 and lista[:k] == [2]
