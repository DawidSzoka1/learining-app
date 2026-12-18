"""Idea: każde zdanie specyfikacji dostaje własny przypadek, a dane dobieramy tak, żeby błędna wersja
dała inny wynik niż poprawna: dane nieposortowane, długość parzysta z niecałkowitą średnią, powtórzenia,
liczby ujemne, jeden element, pusta lista, niezmienność argumentu.
Czas: O(1) (stała liczba małych przypadków), pamięć: O(1)."""
import pytest


def sprawdz(mediana):
    # jeden element i najprostsze przypadki
    assert mediana([7]) == 7
    assert mediana([1, 2]) == 1.5  # średnia niecałkowita: łapie dzielenie całkowite i „bierz dolny/górny”

    # dane nieposortowane, długość nieparzysta i parzysta
    assert mediana([3, 1, 2]) == 2
    assert mediana([9, 1, 5]) == 5
    assert mediana([4, 1, 3, 2]) == 2.5
    assert mediana([10, 1, 2, 20]) == 6

    # powtórzenia: łapie usuwanie duplikatów
    assert mediana([1, 1, 5]) == 1
    assert mediana([2, 2, 2, 8]) == 2

    # liczby ujemne: łapie sortowanie po wartości bezwzględnej
    assert mediana([-5, 1, 2]) == 1
    assert mediana([-3, -1, -2]) == -2

    # liczby zmiennoprzecinkowe
    assert mediana([0.5, 0.25, 1.0]) == 0.5

    # pusta lista
    with pytest.raises(ValueError):
        mediana([])

    # argument nie może zostać zmieniony
    dane = [3, 1, 2]
    mediana(dane)
    assert dane == [3, 1, 2]
