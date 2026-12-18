"""Rozwiązanie wzorcowe: Wyniki z kilku shardów."""


import heapq


def scal_wyniki(listy):
    # W kopcu jeden kandydat z każdej listy: (wartość, numer listy, pozycja w liście).
    # Czas O(n log k), pamięć O(k) plus wynik.
    kopiec = [(lista[0], nr, 0) for nr, lista in enumerate(listy) if lista]
    heapq.heapify(kopiec)
    wynik = []
    while kopiec:
        wartosc, nr, poz = heapq.heappop(kopiec)
        wynik.append(wartosc)
        if poz + 1 < len(listy[nr]):
            heapq.heappush(kopiec, (listy[nr][poz + 1], nr, poz + 1))
    return wynik
