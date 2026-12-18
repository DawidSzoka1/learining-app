"""Wolne rozwiązanie: zwykła lista i sumowanie wycinka przy każdym pytaniu, O(n) na pytanie."""


class SumyPrzedzialow:
    def __init__(self, liczby):
        self.t = list(liczby)

    def zmien(self, i, wartosc):
        self.t[i] = wartosc

    def suma(self, lewy, prawy):
        return sum(self.t[lewy : prawy + 1])
