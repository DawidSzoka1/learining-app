"""Rozwiązanie wzorcowe: Koszt scalania segmentów."""


import heapq


def koszt_scalania(rozmiary):
    # Zachłannie: zawsze scalaj dwa najmniejsze segmenty (duże segmenty powinny być liczone jak najrzadziej).
    # Czas O(n log n), pamięć O(n).
    kopiec = list(rozmiary)
    heapq.heapify(kopiec)
    koszt = 0
    while len(kopiec) > 1:
        nowy = heapq.heappop(kopiec) + heapq.heappop(kopiec)
        koszt += nowy
        heapq.heappush(kopiec, nowy)
    return koszt
