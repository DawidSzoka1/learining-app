"""Rozwiązanie wzorcowe: Kolejka zadań z priorytetami."""


import heapq


def obsluz_kolejke(operacje):
    # Krotka (priorytet, numer, nazwa): numer rośnie z każdym dodaniem, więc rozstrzyga remisy
    # zgodnie z kolejnością dodania i nazwy nigdy nie są porównywane.
    # Czas O(log n) na operację, pamięć O(n).
    kopiec = []
    numer = 0
    wynik = []
    for operacja in operacje:
        if operacja[0] == "dodaj":
            _, nazwa, priorytet = operacja
            heapq.heappush(kopiec, (priorytet, numer, nazwa))
            numer += 1
        elif kopiec:
            wynik.append(heapq.heappop(kopiec)[2])
        else:
            wynik.append(None)
    return wynik
