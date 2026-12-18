"""Testy ukryte: losowe struktury, porównanie z copy.deepcopy i sprawdzenie, że nic nie jest współdzielone."""
import copy
import random

import rozwiazanie
from rozwiazanie import gleboka_kopia
from testhelpers import bez_wywolan


def losowa(rng, glebokosc):
    if glebokosc == 0 or rng.random() < 0.25:
        return rng.choice([rng.randint(-9, 9), rng.random(), "s" + str(rng.randint(0, 9)), None, True])
    rodzaj = rng.choice(["list", "dict", "tuple", "set"])
    n = rng.randint(0, 4)
    if rodzaj == "list":
        return [losowa(rng, glebokosc - 1) for _ in range(n)]
    if rodzaj == "dict":
        return {rng.choice(["a", "b", "c", 1, 2, (1, 2)]): losowa(rng, glebokosc - 1) for _ in range(n)}
    if rodzaj == "tuple":
        return tuple(losowa(rng, glebokosc - 1) for _ in range(n))
    return {rng.randint(0, 20) for _ in range(n)}


def sprawdz_rozlacznosc(a, b, sciezka="obj"):
    """a i b są równe; żaden mutowalny pojemnik nie może być wspólny."""
    assert type(a) is type(b), f"inny typ w {sciezka}: {type(a).__name__} i {type(b).__name__}"
    if isinstance(a, (list, dict, set)):
        assert a is not b, f"ten sam obiekt w {sciezka}"
    if isinstance(a, (list, tuple)):
        for i, (x, y) in enumerate(zip(a, b)):
            sprawdz_rozlacznosc(x, y, f"{sciezka}[{i}]")
    elif isinstance(a, dict):
        for k in a:
            sprawdz_rozlacznosc(a[k], b[k], f"{sciezka}[{k!r}]")


def zepsuj(obj):
    """Zmienia w miejscu każdy mutowalny pojemnik w strukturze."""
    if isinstance(obj, list):
        for x in obj:
            zepsuj(x)
        obj.append("ZMIANA")
    elif isinstance(obj, dict):
        for x in obj.values():
            zepsuj(x)
        obj["ZMIANA"] = 1
    elif isinstance(obj, tuple):
        for x in obj:
            zepsuj(x)
    elif isinstance(obj, set):
        obj.add("ZMIANA")


def test_bez_modulu_copy():
    bez_wywolan(rozwiazanie, "deepcopy", "loads", "dumps")
    zrodlo = open(rozwiazanie.__file__, encoding="utf-8").read()
    assert "import copy" not in zrodlo and "from copy" not in zrodlo, "nie wolno używać modułu copy"
    assert "pickle" not in zrodlo and "json" not in zrodlo


def test_losowe_struktury():
    rng = random.Random(101)
    for _ in range(400):
        oryginal = losowa(rng, 4)
        wzorzec = copy.deepcopy(oryginal)
        kopia = gleboka_kopia(oryginal)
        assert kopia == wzorzec
        assert oryginal == wzorzec, "funkcja zmieniła oryginał"
        sprawdz_rozlacznosc(oryginal, kopia)
        zepsuj(kopia)
        assert oryginal == wzorzec, "zmiana kopii zmieniła oryginał"


def test_krotka_z_lista():
    oryginal = (1, [2, 3], {"k": [4]})
    kopia = gleboka_kopia(oryginal)
    assert isinstance(kopia, tuple)
    kopia[1].append(9)
    kopia[2]["k"].append(9)
    assert oryginal == (1, [2, 3], {"k": [4]})


def test_puste_pojemniki():
    for pusty in ([], {}, (), set()):
        kopia = gleboka_kopia(pusty)
        assert kopia == pusty and type(kopia) is type(pusty)
    lista = []
    assert gleboka_kopia(lista) is not lista


def test_bool_i_none_zostaja():
    assert gleboka_kopia([True, False, None]) == [True, False, None]
    assert gleboka_kopia([True])[0] is True
