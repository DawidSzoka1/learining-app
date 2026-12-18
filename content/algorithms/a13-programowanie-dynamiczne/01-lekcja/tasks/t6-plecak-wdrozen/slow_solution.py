"""Wolne rozwiązanie: rekurencja „weź albo pomiń” bez zapamiętywania, czyli wszystkie 2^n podzbiorów."""


def max_wartosc(czasy, wartosci, pojemnosc):
    def od(i, zostalo):
        if i == len(czasy):
            return 0
        najlepsza = od(i + 1, zostalo)
        if czasy[i] <= zostalo:
            najlepsza = max(najlepsza, wartosci[i] + od(i + 1, zostalo - czasy[i]))
        return najlepsza

    return od(0, pojemnosc)
