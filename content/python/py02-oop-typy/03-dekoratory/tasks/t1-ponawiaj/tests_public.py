"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from rozwiazanie import *  # noqa: F403


def test_sukces_po_dwoch_bledach():
    przerwy = []
    wywolania = []

    @ponawiaj(proby=4, wyjatki=(ConnectionError, TimeoutError), przerwa=0.5, czekaj=przerwy.append)
    def pobierz(url):
        wywolania.append(url)
        if len(wywolania) < 3:
            raise ConnectionError("chwilowy błąd")
        return "tresc " + url

    assert pobierz("x") == "tresc x"
    assert wywolania == ["x", "x", "x"]
    assert przerwy == [0.5, 1.0]


def test_wyczerpane_proby():
    przerwy = []

    @ponawiaj(proby=3, przerwa=1, czekaj=przerwy.append)
    def zawsze_zle():
        raise TimeoutError("za długo")

    with pytest.raises(TimeoutError):
        zawsze_zle()
    assert przerwy == [1, 2]


def test_inny_wyjatek_bez_ponawiania():
    wywolania = []

    @ponawiaj(proby=5, wyjatki=(ConnectionError,), czekaj=lambda s: None)
    def f():
        wywolania.append(1)
        raise ValueError("błąd w danych, ponawianie nic nie da")

    with pytest.raises(ValueError):
        f()
    assert len(wywolania) == 1


def test_zachowuje_nazwe():
    @ponawiaj()
    def moja_funkcja():
        """Opis."""

    assert moja_funkcja.__name__ == "moja_funkcja"
    assert moja_funkcja.__doc__ == "Opis."
