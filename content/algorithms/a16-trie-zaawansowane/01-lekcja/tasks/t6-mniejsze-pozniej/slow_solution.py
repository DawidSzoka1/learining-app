"""Wolne rozwiązanie: dla każdej minuty przegląda wszystkie późniejsze, O(n²)."""


def ile_mniejszych_pozniej(czasy):
    n = len(czasy)
    wynik = []
    for i in range(n):
        x = czasy[i]
        ile = 0
        for j in range(i + 1, n):
            if czasy[j] < x:
                ile += 1
        wynik.append(ile)
    return wynik
