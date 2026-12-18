"""Rozwiązanie wzorcowe: Planer wdrożeń z zależnościami.

Usługi to wierzchołki 0..n-1, para (a, b) w `zaleznosci` to krawędź a -> b: a musi się skończyć, zanim b ruszy.
"""

import heapq


def _graf(n, zaleznosci):
    """Listy sąsiedztwa i stopnie wejściowe. Czas i pamięć O(n + m)."""
    nastepnicy = [[] for _ in range(n)]
    stopien = [0] * n
    for a, b in zaleznosci:
        nastepnicy[a].append(b)
        stopien[b] += 1
    return nastepnicy, stopien


def kolejnosc(n, zaleznosci):
    # Idea: sortowanie topologiczne Kahna, ale zamiast zwykłej kolejki kopiec min:
    # zawsze bierzemy najmniejszy numer spośród gotowych, co daje leksykograficznie najmniejszą kolejność.
    # Jeśli nie da się zdjąć wszystkich wierzchołków, w grafie jest cykl.
    # Czas O((n + m) log n), pamięć O(n + m).
    nastepnicy, stopien = _graf(n, zaleznosci)
    gotowe = [v for v in range(n) if stopien[v] == 0]
    heapq.heapify(gotowe)
    wynik = []
    while gotowe:
        v = heapq.heappop(gotowe)
        wynik.append(v)
        for u in nastepnicy[v]:
            stopien[u] -= 1
            if stopien[u] == 0:
                heapq.heappush(gotowe, u)
    return wynik if len(wynik) == n else None


def czas_minimalny(n, czasy, zaleznosci):
    # Idea: przy nieograniczonej liczbie workerów usługa startuje, gdy skończy się ostatni poprzednik.
    # Najdłuższa ścieżka (ważona czasami) w DAG-u liczona w kolejności topologicznej (Kahn z kolejką FIFO).
    # Czas O(n + m), pamięć O(n + m).
    nastepnicy, stopien = _graf(n, zaleznosci)
    start = [0] * n
    kolejka = [v for v in range(n) if stopien[v] == 0]
    i = 0
    while i < len(kolejka):  # lista jako kolejka: indeks czoła zamiast pop(0)
        v = kolejka[i]
        i += 1
        koniec = start[v] + czasy[v]
        for u in nastepnicy[v]:
            if koniec > start[u]:
                start[u] = koniec
            stopien[u] -= 1
            if stopien[u] == 0:
                kolejka.append(u)
    if len(kolejka) < n:
        return None
    return max(start[v] + czasy[v] for v in range(n))


def harmonogram(n, czasy, zaleznosci, workery):
    # Idea: symulacja zdarzeń. Dwa kopce: gotowe usługi (po numerze) i trwające wdrożenia (po czasie końca).
    # Wolni workerzy biorą najmniejsze numery gotowych; potem przeskakujemy do najbliższego końca wdrożenia
    # i kończymy naraz wszystkie wdrożenia z tym czasem.
    # Czas O((n + m) log n), pamięć O(n + m).
    nastepnicy, stopien = _graf(n, zaleznosci)
    gotowe = [v for v in range(n) if stopien[v] == 0]
    heapq.heapify(gotowe)
    trwajace = []  # (czas_konca, usluga)
    start = [-1] * n
    teraz = 0
    wolni = workery
    zrobione = 0
    while gotowe or trwajace:
        while wolni and gotowe:
            v = heapq.heappop(gotowe)
            start[v] = teraz
            heapq.heappush(trwajace, (teraz + czasy[v], v))
            wolni -= 1
        teraz = trwajace[0][0]
        while trwajace and trwajace[0][0] == teraz:
            _, v = heapq.heappop(trwajace)
            wolni += 1
            zrobione += 1
            for u in nastepnicy[v]:
                stopien[u] -= 1
                if stopien[u] == 0:
                    heapq.heappush(gotowe, u)
    return start if zrobione == n else None


def znajdz_cykl(n, zaleznosci):
    # Idea: DFS z trzema kolorami (0 = nieodwiedzony, 1 = na stosie, 2 = zakończony). Krawędź do wierzchołka
    # w kolorze 1 zamyka cykl; odtwarzamy go po tablicy rodziców. DFS iteracyjny, bo łańcuch może mieć
    # 100 000 wierzchołków, a rekursja w Pythonie kończy się dużo wcześniej.
    # Czas O(n + m), pamięć O(n + m).
    nastepnicy, _ = _graf(n, zaleznosci)
    kolor = [0] * n
    rodzic = [-1] * n
    for zrodlo in range(n):
        if kolor[zrodlo]:
            continue
        kolor[zrodlo] = 1
        stos = [(zrodlo, 0)]  # (wierzchołek, indeks następnej krawędzi do sprawdzenia)
        while stos:
            v, i = stos[-1]
            if i < len(nastepnicy[v]):
                stos[-1] = (v, i + 1)
                u = nastepnicy[v][i]
                if kolor[u] == 0:
                    kolor[u] = 1
                    rodzic[u] = v
                    stos.append((u, 0))
                elif kolor[u] == 1:
                    cykl = [v]
                    while cykl[-1] != u:
                        cykl.append(rodzic[cykl[-1]])
                    cykl.reverse()  # u, ..., v, a krawędź v -> u zamyka cykl
                    return cykl
            else:
                kolor[v] = 2
                stos.pop()
    return None
