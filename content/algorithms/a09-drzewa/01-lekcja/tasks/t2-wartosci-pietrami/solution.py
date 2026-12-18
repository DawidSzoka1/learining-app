"""Rozwiązanie wzorcowe: Wartości piętro po piętrze."""


from collections import deque
from pomocnicze import Wezel, z_poziomow


def wartosci_pietrami(korzen):
    # BFS z kolejką; len(kolejka) na początku obrotu pętli to rozmiar bieżącego piętra.
    # Czas O(n), pamięć O(w).
    if korzen is None:
        return []
    wynik = []
    kolejka = deque([korzen])
    while kolejka:
        pietro = []
        for _ in range(len(kolejka)):
            wezel = kolejka.popleft()
            pietro.append(wezel.wartosc)
            if wezel.lewy is not None:
                kolejka.append(wezel.lewy)
            if wezel.prawy is not None:
                kolejka.append(wezel.prawy)
        wynik.append(pietro)
    return wynik
