"""Wolne rozwiązanie: rekurencja wprost z definicji, bez zapamiętywania. Poprawne, ale wykładnicze."""


def ile_sposobow(n, kroki):
    if n == 0:
        return 1
    return sum(ile_sposobow(n - k, kroki) for k in kroki if k <= n)
