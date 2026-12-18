"""Rozwiązanie naiwne (poprawne, ale za wolne): każde zapytanie przegląda wszystkie frazy."""

import heapq


class Autouzupelnianie:
    def __init__(self):
        self.czestosc = {}

    def dodaj(self, fraza, ile=1):
        self.czestosc[fraza] = self.czestosc.get(fraza, 0) + ile

    def usun(self, fraza):
        self.czestosc.pop(fraza, None)

    def podpowiedzi(self, prefiks):
        # O(D) na zapytanie, D = liczba różnych fraz
        pasujace = [(-c, f) for f, c in self.czestosc.items() if f.startswith(prefiks)]
        return [f for _, f in heapq.nsmallest(3, pasujace)]
