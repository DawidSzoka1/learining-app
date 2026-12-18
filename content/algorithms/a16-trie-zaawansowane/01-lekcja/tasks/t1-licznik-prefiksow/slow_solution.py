"""Wolne rozwiązanie: zbiór słów i przegląd wszystkich słów przy każdym pytaniu o prefiks, O(n · L)."""


class SlownikPrefiksow:
    def __init__(self):
        self.slowa = set()

    def dodaj(self, slowo):
        self.slowa.add(slowo)

    def zawiera(self, slowo):
        return slowo in self.slowa

    def ile_z_prefiksem(self, prefiks):
        return sum(1 for s in self.slowa if s.startswith(prefiks))
