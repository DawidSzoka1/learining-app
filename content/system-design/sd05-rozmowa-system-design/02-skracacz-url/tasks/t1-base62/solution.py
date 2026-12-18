"""Rozwiązanie wzorcowe: kodowanie base62."""

ALFABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
WARTOSC = {znak: i for i, znak in enumerate(ALFABET)}


def koduj(n):
    # Idea: zamiana liczby na system o podstawie 62, reszty z dzielenia to kolejne cyfry od końca.
    # Czas O(log n), pamięć O(log n).
    if n < 0:
        raise ValueError("liczba ujemna")
    if n == 0:
        return ALFABET[0]
    cyfry = []
    while n > 0:
        n, reszta = divmod(n, 62)
        cyfry.append(ALFABET[reszta])
    return "".join(reversed(cyfry))


def dekoduj(kod):
    # Schemat Hornera: wynik = wynik * 62 + wartość kolejnego znaku. Czas O(len(kod)).
    if kod == "":
        raise ValueError("pusty kod")
    wynik = 0
    for znak in kod:
        if znak not in WARTOSC:
            raise ValueError(f"niedozwolony znak: {znak!r}")
        wynik = wynik * 62 + WARTOSC[znak]
    return wynik
