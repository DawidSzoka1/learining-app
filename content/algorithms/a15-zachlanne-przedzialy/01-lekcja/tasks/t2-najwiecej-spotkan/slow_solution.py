"""Wolne rozwiązanie: DP po spotkaniach posortowanych po końcu, każde przegląda wszystkie wcześniejsze, O(n²)."""


def najwiecej_spotkan(spotkania):
    s = sorted(spotkania, key=lambda x: x[1])
    dp = []
    for i, (p, k) in enumerate(s):
        najlepsze = 1
        for j in range(i):
            if s[j][1] <= p and dp[j] + 1 > najlepsze:
                najlepsze = dp[j] + 1
        dp.append(najlepsze)
    return max(dp, default=0)
