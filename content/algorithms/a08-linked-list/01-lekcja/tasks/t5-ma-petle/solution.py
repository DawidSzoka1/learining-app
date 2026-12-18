"""Rozwiązanie wzorcowe: Lista bez końca."""


from pomocnicze import Wezel, do_listy, z_listy


def ma_petle(glowa):
    # Algorytm Floyda (żółw i zając): jeśli jest pętla, szybki wskaźnik dogoni wolny.
    # Wersja robocza: zbiór odwiedzonych węzłów (id), pamięć O(n).
    # Czas O(n), pamięć O(1).
    wolny = szybki = glowa
    while szybki is not None and szybki.nastepny is not None:
        wolny = wolny.nastepny
        szybki = szybki.nastepny.nastepny
        if wolny is szybki:
            return True
    return False
