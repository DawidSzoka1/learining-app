"""Rozwiązanie wzorcowe: Odwrócenie kolejności."""


from pomocnicze import Wezel, do_listy, z_listy


def odwroc(glowa):
    # Trzy zmienne: poprzedni, biezacy, nastepny. Zapamiętaj następny, przepnij, przesuń się.
    # Czas O(n), pamięć O(1).
    poprzedni = None
    biezacy = glowa
    while biezacy is not None:
        nastepny = biezacy.nastepny
        biezacy.nastepny = poprzedni
        poprzedni = biezacy
        biezacy = nastepny
    return poprzedni
