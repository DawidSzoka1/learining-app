"""Rozwiązanie wzorcowe: Najczęstsze tokeny."""


def najczestsze_tokeny(tekst, k):
    # Zliczanie w dict, potem sortowanie różnych słów po (-liczba, słowo).
    # Czas O(n + u log u), u to liczba różnych słów; pamięć O(u).
    licznik = {}
    for slowo in tekst.lower().split():
        licznik[slowo] = licznik.get(slowo, 0) + 1
    kolejnosc = sorted(licznik, key=lambda slowo: (-licznik[slowo], slowo))
    return kolejnosc[:k]
