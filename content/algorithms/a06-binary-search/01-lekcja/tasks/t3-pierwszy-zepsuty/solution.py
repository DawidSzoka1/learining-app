"""Rozwiązanie wzorcowe: Pierwsze zepsute wydanie."""


def pierwszy_zepsuty(n, czy_zepsute):
    # Ten sam szablon; warunkiem jest sama funkcja. lewo == n znaczy, że nic nie jest zepsute.
    # Czas O(log n) wywołań czy_zepsute (dla miliona: najwyżej 20), pamięć O(1).
    lewo, prawo = 0, n
    while lewo < prawo:
        srodek = (lewo + prawo) // 2
        if czy_zepsute(srodek):
            prawo = srodek
        else:
            lewo = srodek + 1
    return lewo if lewo < n else -1
