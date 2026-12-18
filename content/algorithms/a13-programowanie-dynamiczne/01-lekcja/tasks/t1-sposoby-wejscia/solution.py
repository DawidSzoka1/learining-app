"""Rozwiązanie wzorcowe: Na ile sposobów wejść po schodach."""


def ile_sposobow(n, kroki):
    # dp[i] = liczba sposobów wejścia na stopień i. Ostatni ruch miał długość k, więc przed nim stałem
    # na stopniu i - k: dp[i] = suma dp[i - k] po dozwolonych k. Tabulacja od dołu, bez rekurencji.
    # Czas O(n · k) dodawań, pamięć O(n).
    dp = [0] * (n + 1)
    dp[0] = 1
    for i in range(1, n + 1):
        suma = 0
        for k in kroki:
            if k <= i:
                suma += dp[i - k]
        dp[i] = suma
    return dp[n]
