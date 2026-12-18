"""Testy publiczne: Twoje `sprawdz` ma przepuścić poprawną medianę i odrzucić dwie zepsute."""
import pytest

from rozwiazanie import *  # noqa: F403


def mediana_poprawna(liczby):
    if not liczby:
        raise ValueError("pusta lista")
    posortowane = sorted(liczby)
    n = len(posortowane)
    if n % 2 == 1:
        return posortowane[n // 2]
    return (posortowane[n // 2 - 1] + posortowane[n // 2]) / 2


def mediana_bez_sortowania(liczby):
    if not liczby:
        raise ValueError("pusta lista")
    n = len(liczby)
    if n % 2 == 1:
        return liczby[n // 2]
    return (liczby[n // 2 - 1] + liczby[n // 2]) / 2


def mediana_none_dla_pustej(liczby):
    if not liczby:
        return None
    return mediana_poprawna(liczby)


def test_poprawna_przechodzi():
    sprawdz(mediana_poprawna)


def test_bez_sortowania_odrzucona():
    with pytest.raises(BaseException):  # pytest.fail i pytest.raises zgłaszają wyjątek spoza Exception
        sprawdz(mediana_bez_sortowania)


def test_none_dla_pustej_odrzucona():
    with pytest.raises(BaseException):  # pytest.fail i pytest.raises zgłaszają wyjątek spoza Exception
        sprawdz(mediana_none_dla_pustej)
