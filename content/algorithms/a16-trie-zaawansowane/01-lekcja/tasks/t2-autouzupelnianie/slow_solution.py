"""Wolne rozwiązanie: przy każdym zapytaniu filtruje i sortuje wszystkie słowa, O(n · L) na zapytanie."""


class Podpowiadacz:
    def __init__(self, slowa):
        self.slowa = sorted(set(slowa))

    def podpowiedz(self, prefiks):
        return [s for s in self.slowa if s.startswith(prefiks)][:3]
