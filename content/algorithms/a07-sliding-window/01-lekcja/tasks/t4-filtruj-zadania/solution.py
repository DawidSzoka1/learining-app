"""Rozwiązanie wzorcowe: Limit żądań."""


from collections import deque


def filtruj_zadania(czasy, limit, okno):
    # Okno to kolejka czasów przyjętych żądań. Przed decyzją usuwamy z początku te, które
    # wypadły z przedziału (t - okno, t]. Każdy czas wchodzi i wychodzi z kolejki najwyżej raz.
    # Czas O(n), pamięć O(limit).
    przyjete = deque()
    wynik = []
    for t in czasy:
        while przyjete and przyjete[0] <= t - okno:
            przyjete.popleft()
        if len(przyjete) < limit:
            przyjete.append(t)
            wynik.append(True)
        else:
            wynik.append(False)
    return wynik
