"""Wolne rozwiązanie: DP, z każdego pola poprawia wynik wszystkich pól w zasięgu, O(n · k) i O(n) pamięci."""


def najmniej_skokow(skoki):
    n = len(skoki)
    dp = [0] + [float("inf")] * (n - 1)
    for i in range(n):
        for j in range(i + 1, min(n, i + skoki[i] + 1)):
            if dp[i] + 1 < dp[j]:
                dp[j] = dp[i] + 1
    return dp[-1]
