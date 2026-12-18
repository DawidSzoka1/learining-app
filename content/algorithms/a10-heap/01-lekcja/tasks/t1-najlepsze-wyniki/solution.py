"""Rozwiązanie wzorcowe: Najlepsze wyniki wyszukiwania."""


import heapq


def najlepsze_wyniki(oceny, k):
    # Min-heap o rozmiarze k: na wierzchu najsłabsza z k najlepszych ocen.
    # Czas O(n log k), pamięć O(k).
    if k <= 0:
        return []
    kopiec = []
    for ocena in oceny:
        if len(kopiec) < k:
            heapq.heappush(kopiec, ocena)
        elif ocena > kopiec[0]:
            heapq.heapreplace(kopiec, ocena)  # pop + push w jednym kroku
    wynik = []
    while kopiec:
        wynik.append(heapq.heappop(kopiec))  # rosnąco
    wynik.reverse()
    return wynik
