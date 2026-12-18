"""Testy publiczne (te same, które widzisz w treści)."""

from rozwiazanie import *  # noqa: F403


def test_wartosci_proste():
    assert gleboka_kopia(5) == 5
    assert gleboka_kopia("kot") == "kot"
    assert gleboka_kopia(None) is None


def test_lista_list():
    oryginal = [[1, 2], [3]]
    kopia = gleboka_kopia(oryginal)
    assert kopia == oryginal
    assert kopia is not oryginal
    assert kopia[0] is not oryginal[0]
    kopia[0].append(99)
    assert oryginal == [[1, 2], [3]]


def test_przyklad_z_tresci():
    oryginal = {"porty": [80, 443], "tagi": {"a", "b"}, "punkt": (1, [2, 3])}
    kopia = gleboka_kopia(oryginal)
    assert kopia == oryginal
    assert kopia["porty"] is not oryginal["porty"]
    assert kopia["tagi"] is not oryginal["tagi"]
    kopia["porty"].append(8080)
    kopia["punkt"][1].append(4)
    kopia["tagi"].add("c")
    assert oryginal == {"porty": [80, 443], "tagi": {"a", "b"}, "punkt": (1, [2, 3])}
