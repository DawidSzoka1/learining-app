"""Sumy na przedziałach ze zmianami. Treść: TRESC.md. Testy: learn task test <id>."""


class SumyPrzedzialow:
    """Suma na przedziale i zmiana elementu, obie w O(log n)."""

    def __init__(self, liczby):
        raise NotImplementedError

    def zmien(self, i, wartosc):
        raise NotImplementedError

    def suma(self, lewy, prawy):
        raise NotImplementedError
