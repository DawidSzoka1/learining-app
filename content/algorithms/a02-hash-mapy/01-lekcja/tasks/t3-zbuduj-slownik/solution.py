"""Rozwiązanie wzorcowe: Słownik tokenów i kodowanie."""


def zbuduj_slownik(teksty):
    # Nowe słowo dostaje kolejny numer, czyli aktualny rozmiar słownika.
    # Czas O(łączna liczba słów), pamięć O(liczba różnych słów).
    slownik = {}
    for tekst in teksty:
        for slowo in tekst.split():
            if slowo not in slownik:
                slownik[slowo] = len(slownik)
    return slownik


def zakoduj(tekst, slownik):
    # Jedno wyszukanie w słowniku na słowo.
    # Czas O(liczba słów), pamięć O(liczba słów) na wynik.
    return [slownik.get(slowo, -1) for slowo in tekst.split()]
