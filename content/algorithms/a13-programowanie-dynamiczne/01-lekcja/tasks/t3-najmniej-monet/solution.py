"""Rozwiązanie wzorcowe: Najmniej monet."""


def min_monet(nominaly, kwota):
    # dp[x] = najmniejsza liczba monet dająca kwotę x. Ostatnia moneta ma nominał c, więc
    # dp[x] = 1 + min(dp[x - c]). Nieskończoność oznacza „nie da się”.
    # Czas O(kwota · k), pamięć O(kwota).
    niesk = float("inf")
    dp = [0] + [niesk] * kwota
    for x in range(1, kwota + 1):
        najlepsza = niesk
        for c in nominaly:
            if c <= x and dp[x - c] + 1 < najlepsza:
                najlepsza = dp[x - c] + 1
        dp[x] = najlepsza
    return -1 if dp[kwota] == niesk else dp[kwota]
