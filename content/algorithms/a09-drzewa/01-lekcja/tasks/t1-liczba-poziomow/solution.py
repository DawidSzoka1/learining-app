"""Rozwiązanie wzorcowe: Ile poziomów ma drzewo."""


from collections import deque
from pomocnicze import Wezel, z_poziomow


def liczba_poziomow(korzen):
    # DFS (postorder): wynik węzła zależy od wyników dzieci.
    # Czas O(n), pamięć O(h) na stos rekurencji.
    if korzen is None:
        return 0
    return 1 + max(liczba_poziomow(korzen.lewy), liczba_poziomow(korzen.prawy))
