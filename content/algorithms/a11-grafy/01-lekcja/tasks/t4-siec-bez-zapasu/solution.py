"""Rozwiązanie wzorcowe: Sieć bez zapasu."""


from collections import defaultdict, deque


def _lista_sasiedztwa(polaczenia):
    sasiedzi = defaultdict(list)
    for a, b in polaczenia:
        sasiedzi[a].append(b)
        sasiedzi[b].append(a)
    return sasiedzi


def siec_bez_zapasu(n, polaczenia):
    # Graf spójny bez cyklu to drzewo: ma dokładnie n - 1 krawędzi i z serwera 0 widać wszystkie.
    # Sama liczba krawędzi nie wystarczy (cykl + odcięty serwer też daje n - 1), stąd przejście.
    # Czas O(V + E), pamięć O(V + E).
    if len(polaczenia) != n - 1:
        return False
    sasiedzi = _lista_sasiedztwa(polaczenia)
    odwiedzone = {0}
    stos = [0]
    while stos:
        serwer = stos.pop()
        for sasiad in sasiedzi[serwer]:
            if sasiad not in odwiedzone:
                odwiedzone.add(sasiad)
                stos.append(sasiad)
    return len(odwiedzone) == n
