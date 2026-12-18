"""Rozwiązanie wzorcowe: Najtańsza trasa z limitem przesiadek."""


def najtansza_trasa(n, loty, start, cel, k):
    # Bellman-Ford z ograniczoną liczbą rund. Po rundzie numer r tablica `ceny` zawiera najtańsze
    # dojazdy używające najwyżej r lotów. Runda czyta z kopii sprzed rundy, żeby jeden przebieg
    # nie skleił kilku lotów. Rund jest k + 1. Czas O(k · E), pamięć O(V).
    niesk = float("inf")
    ceny = [niesk] * n
    ceny[start] = 0
    for _ in range(k + 1):
        poprzednie = list(ceny)
        zmiana = False
        for a, b, c in loty:
            if poprzednie[a] + c < ceny[b]:
                ceny[b] = poprzednie[a] + c
                zmiana = True
        if not zmiana:
            break
    return -1 if ceny[cel] == niesk else ceny[cel]
