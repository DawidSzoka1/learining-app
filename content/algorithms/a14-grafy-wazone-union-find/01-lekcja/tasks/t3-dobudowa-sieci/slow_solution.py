"""Wolne rozwiązanie: Kruskal z tablicą etykiet grup. Każde łączenie przepisuje etykiety pętlą po n, razem O(V^2)."""


def koszt_dobudowy(n, istniejace, propozycje):
    grupa = list(range(n))

    def polacz(a, b):
        ga, gb = grupa[a], grupa[b]
        if ga == gb:
            return False
        for i in range(n):
            if grupa[i] == gb:
                grupa[i] = ga
        return True

    grupy = n
    for a, b in istniejace:
        if polacz(a, b):
            grupy -= 1
    koszt = 0
    for a, b, c in sorted(propozycje, key=lambda p: p[2]):
        if polacz(a, b):
            grupy -= 1
            koszt += c
    return koszt if grupy == 1 else -1
