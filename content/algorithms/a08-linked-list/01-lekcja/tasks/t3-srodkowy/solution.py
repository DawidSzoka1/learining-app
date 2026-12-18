"""Rozwiązanie wzorcowe: Środkowy węzeł."""


from pomocnicze import Wezel, do_listy, z_listy


def srodkowy(glowa):
    # Wolny wskaźnik o 1, szybki o 2. Gdy szybki dojdzie do końca, wolny jest w środku
    # (przy parzystej długości w drugim z dwóch środkowych).
    # Czas O(n), jedno przejście; pamięć O(1).
    wolny = szybki = glowa
    while szybki is not None and szybki.nastepny is not None:
        wolny = wolny.nastepny
        szybki = szybki.nastepny.nastepny
    return None if wolny is None else wolny.wartosc
