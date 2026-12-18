"""Rozwiązanie wzorcowe: Słowo na planszy."""


def slowo_na_planszy(plansza, slowo):
    # Start z każdego pola; DFS po sąsiadach ze zbiorem zajętych pól, który przy powrocie zwalniamy.
    # Czas O(W * K * 3^L) (W*K pól, L długość słowa), pamięć O(L).
    if not slowo:
        return True
    if not plansza:
        return False
    wiersze, kolumny = len(plansza), len(plansza[0])
    zajete = set()

    def idz(w, k, i):
        if i == len(slowo):
            return True
        if not (0 <= w < wiersze and 0 <= k < kolumny):
            return False
        if (w, k) in zajete or plansza[w][k] != slowo[i]:
            return False
        zajete.add((w, k))
        znalezione = any(idz(w + dw, k + dk, i + 1) for dw, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        zajete.remove((w, k))
        return znalezione

    return any(idz(w, k, 0) for w in range(wiersze) for k in range(kolumny))
