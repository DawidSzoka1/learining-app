"""Wolne rozwiązanie: każde nowe okno porównuje z każdym dotychczas scalonym, O(n²)."""


def scal_okna(okna):
    wynik = []
    for p, k in okna:
        nowe = []
        for a, b in wynik:
            if b < p or a > k:
                nowe.append((a, b))
            else:
                p, k = min(p, a), max(k, b)
        nowe.append((p, k))
        wynik = nowe
    return sorted(wynik)
