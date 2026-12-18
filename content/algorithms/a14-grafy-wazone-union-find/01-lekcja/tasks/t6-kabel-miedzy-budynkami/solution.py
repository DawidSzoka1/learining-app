"""Rozwiązanie wzorcowe: Kabel między budynkami."""


def min_dlugosc_kabla(punkty):
    # Algorytm Prima w wersji dla grafu pełnego. Dla każdego punktu spoza drzewa pamiętam odległość
    # do najbliższego punktu w drzewie. W każdym kroku dołączam najbliższy punkt i poprawiam odległości
    # pozostałych. Bez kopca i bez listy krawędzi: czas O(n^2), pamięć O(n).
    n = len(punkty)
    niesk = float("inf")
    najblizej = [niesk] * n
    najblizej[0] = 0
    w_drzewie = [False] * n
    suma = 0
    for _ in range(n):
        u, najlepsza = -1, niesk
        for v in range(n):
            if not w_drzewie[v] and najblizej[v] < najlepsza:
                u, najlepsza = v, najblizej[v]
        w_drzewie[u] = True
        suma += najlepsza
        ux, uy = punkty[u]
        for v in range(n):
            if not w_drzewie[v]:
                d = abs(ux - punkty[v][0]) + abs(uy - punkty[v][1])
                if d < najblizej[v]:
                    najblizej[v] = d
    return suma
