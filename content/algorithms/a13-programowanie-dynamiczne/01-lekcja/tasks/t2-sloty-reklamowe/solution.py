"""Rozwiązanie wzorcowe: Sloty reklamowe."""


def najlepszy_zysk(zyski):
    # dp[i] = najlepszy zysk z pierwszych i slotów. Ostatni slot albo pomijam (dp[i - 1]),
    # albo biorę i wtedy poprzedniego nie wolno (dp[i - 2] + zysk). Potrzebne są tylko dwa ostatnie
    # stany, więc zamiast listy wystarczą dwie zmienne. Czas O(n), pamięć O(1).
    dwa_wstecz, jeden_wstecz = 0, 0
    for zysk in zyski:
        dwa_wstecz, jeden_wstecz = jeden_wstecz, max(jeden_wstecz, dwa_wstecz + zysk)
    return jeden_wstecz
