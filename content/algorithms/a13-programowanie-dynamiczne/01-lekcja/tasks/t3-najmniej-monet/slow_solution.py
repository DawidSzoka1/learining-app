"""Wolne rozwiązanie: rekurencja wprost z definicji, bez zapamiętywania. Poprawne, ale wykładnicze."""
import sys

sys.setrecursionlimit(100_000)


def min_monet(nominaly, kwota):
    niesk = float("inf")

    def ile(x):
        if x == 0:
            return 0
        najlepsza = niesk
        for c in nominaly:
            if c <= x:
                najlepsza = min(najlepsza, ile(x - c) + 1)
        return najlepsza

    wynik = ile(kwota)
    return -1 if wynik == niesk else wynik
