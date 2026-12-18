"""Rozwiązanie wzorcowe: Mediana czasów odpowiedzi na bieżąco."""


import heapq


def mediany_na_biezaco(czasy):
    # Dwa kopce: "dolna" to max-heap (przez negację) z mniejszą połową, "gorna" to min-heap z większą.
    # Niezmiennik: len(dolna) == len(gorna) albo len(dolna) == len(gorna) + 1.
    # Czas O(log n) na pomiar, pamięć O(n).
    dolna, gorna = [], []
    wynik = []
    for czas in czasy:
        heapq.heappush(dolna, -czas)
        heapq.heappush(gorna, -heapq.heappop(dolna))  # największy z dolnej połowy idzie do górnej
        if len(gorna) > len(dolna):
            heapq.heappush(dolna, -heapq.heappop(gorna))
        if len(dolna) > len(gorna):
            wynik.append(float(-dolna[0]))
        else:
            wynik.append((-dolna[0] + gorna[0]) / 2)
    return wynik
