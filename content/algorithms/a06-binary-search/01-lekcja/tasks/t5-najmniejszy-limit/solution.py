"""Rozwiązanie wzorcowe: Limit tokenów na paczkę."""


def najmniejszy_limit(tokeny, k):
    # Szukamy binarnie po wartości limitu. Warunek "da się zmieścić w k paczkach" jest monotoniczny:
    # jeśli działa dla limitu L, działa też dla L + 1. Sprawdzenie zachłanne: dokładaj dokument
    # do bieżącej paczki, a gdy się nie mieści, otwórz nową.
    # Zakres: od max(tokeny) (największy dokument musi się zmieścić) do sum(tokeny).
    # Czas O(n log S), S = sum(tokeny); pamięć O(1).
    if not tokeny:
        return 0

    def miesci_sie(limit):
        paczki, biezaca = 1, 0
        for t in tokeny:
            if biezaca + t > limit:
                paczki += 1
                biezaca = 0
            biezaca += t
        return paczki <= k

    lewo, prawo = max(tokeny), sum(tokeny)
    while lewo < prawo:
        srodek = (lewo + prawo) // 2
        if miesci_sie(srodek):
            prawo = srodek
        else:
            lewo = srodek + 1
    return lewo
