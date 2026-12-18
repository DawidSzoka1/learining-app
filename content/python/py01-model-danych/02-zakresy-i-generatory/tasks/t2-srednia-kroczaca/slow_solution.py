"""Poprawne, ale wolne: każde wywołanie sumuje całe okno od nowa, czyli O(n) na wywołanie."""


def stworz_srednia_kroczaca(n):
    if n < 1:
        raise ValueError("n musi być dodatnie")
    pomiary = []

    def dodaj(x):
        pomiary.append(x)
        okno = pomiary[-n:]
        return sum(okno) / len(okno)

    return dodaj
