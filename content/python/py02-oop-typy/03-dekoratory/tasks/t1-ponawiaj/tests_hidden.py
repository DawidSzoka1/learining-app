"""Testy ukryte: losowe scenariusze błędów porównane z prostą symulacją, argumenty, walidacja."""
import random

import pytest

from rozwiazanie import ponawiaj


class Przejsciowy(Exception):
    pass


class Trwaly(Exception):
    pass


def symulacja(scenariusz, proby, przerwa):
    """scenariusz: lista 'ok' / 'p' (błąd przejściowy) / 't' (błąd trwały) dla kolejnych wywołań.
    Zwraca (wynik, liczba_wywolan, przerwy), gdzie wynik to 'ok', 'p' albo 't'."""
    przerwy = []
    for k in range(1, proby + 1):
        zdarzenie = scenariusz[k - 1]
        if zdarzenie == "ok":
            return "ok", k, przerwy
        if zdarzenie == "t":
            return "t", k, przerwy
        if k == proby:
            return "p", k, przerwy
        przerwy.append(przerwa * 2 ** (k - 1))
    raise AssertionError


def test_losowe_scenariusze():
    rng = random.Random(801)
    for _ in range(500):
        proby = rng.randint(1, 6)
        przerwa = rng.choice([0, 0.5, 1, 3])
        scenariusz = [rng.choice(["ok", "p", "p", "p", "t"]) for _ in range(proby)]
        przerwy, licznik = [], []

        @ponawiaj(proby=proby, wyjatki=(Przejsciowy,), przerwa=przerwa, czekaj=przerwy.append)
        def f(a, b=0):
            licznik.append((a, b))
            zdarzenie = scenariusz[len(licznik) - 1]
            if zdarzenie == "p":
                raise Przejsciowy(len(licznik))
            if zdarzenie == "t":
                raise Trwaly(len(licznik))
            return a + b

        wynik, ile, oczekiwane_przerwy = symulacja(scenariusz, proby, przerwa)
        if wynik == "ok":
            assert f(2, b=3) == 5
        elif wynik == "t":
            with pytest.raises(Trwaly):
                f(2, b=3)
        else:
            with pytest.raises(Przejsciowy) as info:
                f(2, b=3)
            assert info.value.args == (proby,), "ma polecieć wyjątek z OSTATNIEJ próby"
        assert licznik == [(2, 3)] * ile, (scenariusz, proby)
        assert przerwy == oczekiwane_przerwy, (scenariusz, proby)


def test_kazde_wywolanie_liczy_od_nowa():
    przerwy = []
    stan = {"n": 0}

    @ponawiaj(proby=2, przerwa=1, czekaj=przerwy.append)
    def co_drugie():
        stan["n"] += 1
        if stan["n"] % 2 == 1:
            raise OSError("nieparzyste wywołanie")
        return stan["n"]

    assert [co_drugie(), co_drugie(), co_drugie()] == [2, 4, 6]
    assert przerwy == [1, 1, 1]


def test_domyslne_parametry():
    licznik = []

    @ponawiaj(czekaj=lambda s: None)
    def f():
        licznik.append(1)
        raise KeyError("x")

    with pytest.raises(KeyError):
        f()
    assert len(licznik) == 3, "domyślnie 3 próby i ponawianie po każdym Exception"


def test_czekaj_wolane_takze_dla_zerowej_przerwy():
    przerwy = []

    @ponawiaj(proby=3, czekaj=przerwy.append)
    def f():
        raise ValueError

    with pytest.raises(ValueError):
        f()
    assert przerwy == [0, 0]


def test_base_exception_nie_jest_lapany():
    licznik = []

    @ponawiaj(proby=5, czekaj=lambda s: None)
    def f():
        licznik.append(1)
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        f()
    assert len(licznik) == 1


@pytest.mark.parametrize("proby", [0, -1, -7])
def test_zle_proby(proby):
    with pytest.raises(ValueError):
        ponawiaj(proby=proby)


def test_metadane_i_wynik_none():
    @ponawiaj(proby=2)
    def nic(x, *, klucz=None):
        """Dokumentacja funkcji nic."""
        return None

    assert nic.__name__ == "nic"
    assert nic.__doc__ == "Dokumentacja funkcji nic."
    assert nic(1, klucz=2) is None


def test_jeden_dekorator_wiele_funkcji():
    przerwy = []
    dekorator = ponawiaj(proby=2, przerwa=5, czekaj=przerwy.append)
    wywolania = {"a": 0, "b": 0}

    @dekorator
    def a():
        wywolania["a"] += 1
        if wywolania["a"] == 1:
            raise RuntimeError
        return "a"

    @dekorator
    def b():
        wywolania["b"] += 1
        return "b"

    assert (a(), b()) == ("a", "b")
    assert wywolania == {"a": 2, "b": 1}
    assert przerwy == [5]
