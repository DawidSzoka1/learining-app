"""Rozwiązanie wzorcowe: Czy serwery się widzą."""


from collections import defaultdict, deque


def _lista_sasiedztwa(polaczenia):
    sasiedzi = defaultdict(list)
    for a, b in polaczenia:
        sasiedzi[a].append(b)
        sasiedzi[b].append(a)
    return sasiedzi


def czy_sie_widza(polaczenia, start, cel):
    # DFS na własnym stosie + zbiór odwiedzonych.
    # Czas O(V + E), pamięć O(V + E).
    if start == cel:
        return True
    sasiedzi = _lista_sasiedztwa(polaczenia)
    odwiedzone = {start}
    stos = [start]
    while stos:
        serwer = stos.pop()
        for sasiad in sasiedzi[serwer]:
            if sasiad == cel:
                return True
            if sasiad not in odwiedzone:
                odwiedzone.add(sasiad)
                stos.append(sasiad)
    return False
