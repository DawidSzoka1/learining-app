"""Wolne rozwiązanie: po każdym połączeniu liczy wszystkie grupy od nowa przejściem po grafie, O(q · (n + q))."""


def najwieksza_grupa(n, polaczenia):
    wyniki = []
    sasiedzi = [[] for _ in range(n)]
    for a, b in polaczenia:
        sasiedzi[a].append(b)
        sasiedzi[b].append(a)
        widziane = [False] * n
        najwieksza = 0
        for s in range(n):
            if widziane[s]:
                continue
            widziane[s] = True
            stos, ile = [s], 0
            while stos:
                u = stos.pop()
                ile += 1
                for v in sasiedzi[u]:
                    if not widziane[v]:
                        widziane[v] = True
                        stos.append(v)
            if ile > najwieksza:
                najwieksza = ile
        wyniki.append(najwieksza)
    return wyniki
