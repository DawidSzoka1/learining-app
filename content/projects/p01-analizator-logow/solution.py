"""Rozwiązanie wzorcowe: Analizator logów serwera.

Wpis logu: (czas, endpoint, status, ms), wpisy posortowane rosnąco po czasie.
"""

import heapq
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict


def top_endpointy(logi, k):
    # Idea: zliczanie w słowniku, potem k największych przez kopiec rozmiaru k.
    # Klucz (-liczba, nazwa) daje kolejność: więcej żądań, przy remisie nazwa alfabetycznie.
    # Czas O(n + D log k), pamięć O(D), D = liczba różnych endpointów.
    licznik = Counter(e[1] for e in logi)
    najlepsze = heapq.nsmallest(k, licznik.items(), key=lambda p: (-p[1], p[0]))
    return [(nazwa, ile) for nazwa, ile in najlepsze]


def szczyt_ruchu(logi, w):
    # Idea: okno przesuwne na posortowanych czasach. Lewy koniec i to start okna [t_i, t_i + w - 1],
    # prawy wskaźnik j przesuwa się tylko do przodu, więc łącznie O(n).
    # Ostra nierówność przy aktualizacji zostawia najwcześniejszy start.
    # Czas O(n), dodatkowa pamięć O(1) (nie kopiujemy listy).
    n = len(logi)
    najlepiej, start = 0, logi[0][0]
    j = 0
    for i in range(n):
        koniec = logi[i][0] + w - 1
        if j < i:
            j = i
        while j < n and logi[j][0] <= koniec:
            j += 1
        if j - i > najlepiej:
            najlepiej, start = j - i, logi[i][0]
    return (najlepiej, start)


def percentyle(logi, p):
    # Idea: grupowanie czasów odpowiedzi po endpointach, sortowanie każdej grupy
    # i wybór elementu o randze ceil(p * m / 100) (metoda najbliższej rangi).
    # Czas O(n log n), pamięć O(n).
    grupy = defaultdict(list)
    for _, endpoint, _, ms in logi:
        grupy[endpoint].append(ms)
    wynik = {}
    for endpoint, czasy in grupy.items():
        czasy.sort()
        ranga = (p * len(czasy) + 99) // 100  # ceil bez liczb zmiennoprzecinkowych
        wynik[endpoint] = czasy[ranga - 1]
    return wynik


def bledy_w_przedzialach(logi, zapytania):
    # Idea: czasy błędów (status >= 500) są już posortowane, więc liczba błędów w [od, do]
    # to różnica dwóch wyszukiwań binarnych.
    # Czas O(n + q log n), pamięć O(liczba błędów + q).
    czasy_bledow = [e[0] for e in logi if e[2] >= 500]
    return [bisect_right(czasy_bledow, do) - bisect_left(czasy_bledow, od) for od, do in zapytania]
