"""Rozwiązanie wzorcowe: Ścieżki decyzji."""


from collections import deque
from pomocnicze import Wezel, z_poziomow


def sciezki_decyzji(korzen):
    # DFS (preorder) z bieżącą drogą: dopisz węzeł, zejdź niżej, przy powrocie zdejmij.
    # Czas O(n * h) przez kopiowanie dróg, pamięć O(h) plus wynik.
    wynik = []
    droga = []

    def idz(wezel):
        if wezel is None:
            return
        droga.append(wezel.wartosc)
        if wezel.lewy is None and wezel.prawy is None:
            wynik.append(list(droga))
        else:
            idz(wezel.lewy)
            idz(wezel.prawy)
        droga.pop()

    idz(korzen)
    return wynik
