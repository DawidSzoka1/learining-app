"""Rozwiązanie wzorcowe: Czas rozgłoszenia."""


import heapq


def czas_rozgloszenia(n, lacza, zrodlo):
    # Algorytm Dijkstry: w kopcu pary (czas dotarcia, serwer). Zdejmuję najbliższy serwer, a jeśli
    # wpis jest nieaktualny (znam już lepszy czas), pomijam go. Wynik to największa z najkrótszych dróg.
    # Czas O((V + E) log V), pamięć O(V + E).
    sasiedzi = [[] for _ in range(n)]
    for a, b, w in lacza:
        sasiedzi[a].append((b, w))
    niesk = float("inf")
    odl = [niesk] * n
    odl[zrodlo] = 0
    kopiec = [(0, zrodlo)]
    while kopiec:
        d, u = heapq.heappop(kopiec)
        if d > odl[u]:
            continue
        for v, w in sasiedzi[u]:
            nowa = d + w
            if nowa < odl[v]:
                odl[v] = nowa
                heapq.heappush(kopiec, (nowa, v))
    najdalej = max(odl)
    return -1 if najdalej == niesk else najdalej
