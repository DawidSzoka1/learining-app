"""Rozwiązanie wzorcowe: Najmniej przeskoków."""


from collections import defaultdict, deque


def _lista_sasiedztwa(polaczenia):
    sasiedzi = defaultdict(list)
    for a, b in polaczenia:
        sasiedzi[a].append(b)
        sasiedzi[b].append(a)
    return sasiedzi


def najmniej_przeskokow(polaczenia, start, cel):
    # BFS: wierzchołki wychodzą z kolejki w kolejności odległości od startu.
    # Czas O(V + E), pamięć O(V + E).
    if start == cel:
        return 0
    sasiedzi = _lista_sasiedztwa(polaczenia)
    odwiedzone = {start}
    kolejka = deque([(start, 0)])
    while kolejka:
        usluga, odleglosc = kolejka.popleft()
        for sasiad in sasiedzi[usluga]:
            if sasiad == cel:
                return odleglosc + 1
            if sasiad not in odwiedzone:
                odwiedzone.add(sasiad)
                kolejka.append((sasiad, odleglosc + 1))
    return -1
