"""Rozwiązanie wzorcowe: Odległość edycyjna."""


def odleglosc(a, b):
    # dp[i][j] = odległość a[:i] od b[:j]. Równe ostatnie znaki nic nie kosztują (dp[i-1][j-1]).
    # Różne: 1 + min(usunięcie dp[i-1][j], wstawienie dp[i][j-1], zamiana dp[i-1][j-1]).
    # Wiersz zależy tylko od poprzedniego, więc trzymam jeden wiersz o długości krótszego napisu
    # i zmienną `skos` z wartością dp[i-1][j-1]. Czas O(n · m), pamięć O(min(n, m)).
    if len(b) > len(a):
        a, b = b, a
    wiersz = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        skos = wiersz[0]
        wiersz[0] = i
        for j, y in enumerate(b, 1):
            gora = wiersz[j]
            if x == y:
                wiersz[j] = skos
            else:
                wiersz[j] = 1 + min(gora, wiersz[j - 1], skos)
            skos = gora
    return wiersz[-1]
