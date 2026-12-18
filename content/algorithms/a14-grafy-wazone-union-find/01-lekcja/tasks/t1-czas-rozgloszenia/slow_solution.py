"""Wolne rozwiązanie: Dijkstra bez kopca. Najbliższy nieobsłużony serwer jest szukany pętlą, razem O(V^2)."""


def czas_rozgloszenia(n, lacza, zrodlo):
    sasiedzi = [[] for _ in range(n)]
    for a, b, w in lacza:
        sasiedzi[a].append((b, w))
    niesk = float("inf")
    odl = [niesk] * n
    odl[zrodlo] = 0
    gotowy = [False] * n
    for _ in range(n):
        u, najlepsza = -1, niesk
        for v in range(n):
            if not gotowy[v] and odl[v] < najlepsza:
                u, najlepsza = v, odl[v]
        if u == -1:
            break
        gotowy[u] = True
        for v, w in sasiedzi[u]:
            if najlepsza + w < odl[v]:
                odl[v] = najlepsza + w
    najdalej = max(odl)
    return -1 if najdalej == niesk else najdalej
