"""Rozwiązanie wzorcowe: Pozycja identyfikatora."""


def znajdz(identyfikatory, szukany):
    # Przedział domknięty [lewo, prawo]; kończymy, gdy jest pusty.
    # Czas O(log n), pamięć O(1).
    lewo, prawo = 0, len(identyfikatory) - 1
    while lewo <= prawo:
        srodek = (lewo + prawo) // 2
        if identyfikatory[srodek] == szukany:
            return srodek
        if identyfikatory[srodek] < szukany:
            lewo = srodek + 1
        else:
            prawo = srodek - 1
    return -1
