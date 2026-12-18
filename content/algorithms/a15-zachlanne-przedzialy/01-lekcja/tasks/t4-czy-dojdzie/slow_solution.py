"""Wolne rozwiązanie: zaznacza w liście każde pole osiągalne z każdego osiągalnego pola, O(n · k) i O(n) pamięci."""


def czy_dojdzie(skoki):
    n = len(skoki)
    osiagalne = [False] * n
    osiagalne[0] = True
    for i in range(n):
        if osiagalne[i]:
            for j in range(i + 1, min(n, i + skoki[i] + 1)):
                osiagalne[j] = True
    return osiagalne[-1]
