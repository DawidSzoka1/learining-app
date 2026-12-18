"""Rozwiązanie naiwne (poprawne, ale za wolne): wybór minimum przeglądem tablicy, BFS po każdej awarii."""


def _sasiedzi(n, lacza, pomin=()):
    graf = [[] for _ in range(n)]
    for i, (a, b, w) in enumerate(lacza):
        if i not in pomin:
            graf[a].append((b, w))
            graf[b].append((a, w))
    return graf


def _dijkstra_tablicowy(n, lacza, zrodlo):
    # O(n^2): w każdym kroku przegląd wszystkich wierzchołków w poszukiwaniu minimum
    graf = _sasiedzi(n, lacza)
    INF = float("inf")
    dist = [INF] * n
    rodzic = [-1] * n
    gotowy = [False] * n
    dist[zrodlo] = 0
    for _ in range(n):
        v, najlepsza = -1, INF
        for u in range(n):
            if not gotowy[u] and dist[u] < najlepsza:
                v, najlepsza = u, dist[u]
        if v < 0:
            break
        gotowy[v] = True
        for u, w in graf[v]:
            if dist[v] + w < dist[u]:
                dist[u] = dist[v] + w
                rodzic[u] = v
    return dist, rodzic


def opoznienia(n, lacza, zrodlo):
    dist, _ = _dijkstra_tablicowy(n, lacza, zrodlo)
    return [d if d != float("inf") else -1 for d in dist]


def trasa(n, lacza, a, b):
    dist, rodzic = _dijkstra_tablicowy(n, lacza, a)
    if dist[b] == float("inf"):
        return None
    sciezka = [b]
    while sciezka[-1] != a:
        sciezka.append(rodzic[sciezka[-1]])
    return dist[b], sciezka[::-1]


def _liczba_skladowych(n, graf):
    widziany = [False] * n
    ile = 0
    for s in range(n):
        if widziany[s]:
            continue
        ile += 1
        widziany[s] = True
        stos = [s]
        while stos:
            v = stos.pop()
            for u, _ in graf[v]:
                if not widziany[u]:
                    widziany[u] = True
                    stos.append(u)
    return ile


def skladowe_po_awariach(n, lacza, awarie):
    # O(q * (n + m)): po każdej awarii liczymy składowe od nowa
    wynik = []
    zepsute = set()
    for i in awarie:
        zepsute.add(i)
        wynik.append(_liczba_skladowych(n, _sasiedzi(n, lacza, zepsute)))
    return wynik


def koszt_szkieletu(n, lacza):
    # Prim tablicowy O(n^2 + m)
    graf = _sasiedzi(n, lacza)
    INF = float("inf")
    najtanszy = [INF] * n
    w_drzewie = [False] * n
    najtanszy[0] = 0
    koszt = 0
    for _ in range(n):
        v, najlepsza = -1, INF
        for u in range(n):
            if not w_drzewie[u] and najtanszy[u] < najlepsza:
                v, najlepsza = u, najtanszy[u]
        if v < 0:
            return -1
        w_drzewie[v] = True
        koszt += najlepsza
        for u, w in graf[v]:
            if not w_drzewie[u] and w < najtanszy[u]:
                najtanszy[u] = w
    return koszt
