"""Rozwiązanie wzorcowe: Rejestr z szybkim minimum."""


class Rejestr:
    # Każdy wpis na stosie to para (pomiar, minimum wszystkich pomiarów do tego miejsca włącznie).
    # Po usunięciu wierzchu minimum reszty leży w nowym wierzchu.
    # Każda metoda O(1) czasu, pamięć O(n).

    def __init__(self):
        self.stos = []

    def dodaj(self, x):
        najmniejszy = x if not self.stos else min(x, self.stos[-1][1])
        self.stos.append((x, najmniejszy))

    def usun_ostatni(self):
        if not self.stos:
            return None
        return self.stos.pop()[0]

    def ostatni(self):
        if not self.stos:
            return None
        return self.stos[-1][0]

    def minimum(self):
        if not self.stos:
            return None
        return self.stos[-1][1]
