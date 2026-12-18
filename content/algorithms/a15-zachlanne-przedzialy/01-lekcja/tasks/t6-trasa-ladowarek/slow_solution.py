"""Wolne rozwiązanie: symuluje okrążenie z każdego startu po kolei, O(n²)."""


def start_trasy(energia, koszt):
    n = len(energia)
    for start in range(n):
        bateria = 0
        for krok in range(n):
            i = (start + krok) % n
            bateria += energia[i] - koszt[i]
            if bateria < 0:
                break
        else:
            return start
    return -1
