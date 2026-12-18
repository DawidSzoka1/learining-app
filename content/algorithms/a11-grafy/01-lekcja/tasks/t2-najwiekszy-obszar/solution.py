"""Rozwiązanie wzorcowe: Największy zajęty obszar."""


from collections import defaultdict, deque


def _lista_sasiedztwa(polaczenia):
    sasiedzi = defaultdict(list)
    for a, b in polaczenia:
        sasiedzi[a].append(b)
        sasiedzi[b].append(a)
    return sasiedzi


def najwiekszy_obszar(mapa):
    # Z każdej nieodwiedzonej jedynki startuje przejście, które liczy pola obszaru.
    # Czas O(wiersze * kolumny), pamięć O(wiersze * kolumny). Wejście nie jest zmieniane.
    if not mapa:
        return 0
    wiersze, kolumny = len(mapa), len(mapa[0])
    odwiedzone = set()
    najwiekszy = 0
    for w in range(wiersze):
        for k in range(kolumny):
            if mapa[w][k] != 1 or (w, k) in odwiedzone:
                continue
            odwiedzone.add((w, k))
            stos = [(w, k)]
            rozmiar = 0
            while stos:
                a, b = stos.pop()
                rozmiar += 1
                for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    na, nb = a + da, b + db
                    if (0 <= na < wiersze and 0 <= nb < kolumny
                            and mapa[na][nb] == 1 and (na, nb) not in odwiedzone):
                        odwiedzone.add((na, nb))
                        stos.append((na, nb))
            najwiekszy = max(najwiekszy, rozmiar)
    return najwiekszy
