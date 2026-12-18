"""Wolne rozwiązanie: rekurencja wprost z definicji, bez zapamiętywania. Poprawne, ale wykładnicze."""
import sys

sys.setrecursionlimit(100_000)


def dlugosc_wspolnej(a, b):
    def od(i, j):
        if i == len(a) or j == len(b):
            return 0
        if a[i] == b[j]:
            return 1 + od(i + 1, j + 1)
        return max(od(i + 1, j), od(i, j + 1))

    return od(0, 0)
