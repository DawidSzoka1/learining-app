"""Rozwiązanie wzorcowe: Rozchodzenie się aktualizacji."""


from collections import defaultdict, deque


def _lista_sasiedztwa(polaczenia):
    sasiedzi = defaultdict(list)
    for a, b in polaczenia:
        sasiedzi[a].append(b)
        sasiedzi[b].append(a)
    return sasiedzi


def czas_aktualizacji(siatka):
    # BFS z wielu źródeł naraz: na starcie w kolejce są wszystkie serwery z nową wersją.
    # Czas O(wiersze * kolumny), pamięć O(wiersze * kolumny). Wejście nie jest zmieniane.
    if not siatka:
        return 0
    wiersze, kolumny = len(siatka), len(siatka[0])
    kolejka = deque()
    stare = set()
    for w in range(wiersze):
        for k in range(kolumny):
            if siatka[w][k] == 2:
                kolejka.append((w, k, 0))
            elif siatka[w][k] == 1:
                stare.add((w, k))
    minuty = 0
    while kolejka:
        w, k, minuta = kolejka.popleft()
        minuty = minuta
        for dw, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            pole = (w + dw, k + dk)
            if pole in stare:
                stare.remove(pole)
                kolejka.append((pole[0], pole[1], minuta + 1))
    return -1 if stare else minuty
