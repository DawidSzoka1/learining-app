"""Rozwiązanie wzorcowe: Wspólna część dwóch wersji."""


def dlugosc_wspolnej(a, b):
    # dp[i][j] = długość najdłuższego wspólnego podciągu a[:i] i b[:j]. Gdy ostatnie elementy są równe,
    # biorę je do wyniku: dp[i-1][j-1] + 1. W przeciwnym razie odrzucam jeden z nich:
    # max(dp[i-1][j], dp[i][j-1]). Trzymam tylko poprzedni i bieżący wiersz.
    # Czas O(n · m), pamięć O(m).
    poprzedni = [0] * (len(b) + 1)
    for x in a:
        biezacy = [0]
        for j, y in enumerate(b, 1):
            if x == y:
                biezacy.append(poprzedni[j - 1] + 1)
            else:
                gora, lewo = poprzedni[j], biezacy[j - 1]
                biezacy.append(gora if gora > lewo else lewo)
        poprzedni = biezacy
    return poprzedni[-1]
