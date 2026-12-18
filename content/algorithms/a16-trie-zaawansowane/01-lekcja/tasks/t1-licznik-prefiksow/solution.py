"""Rozwiązanie wzorcowe: Słownik z licznikiem prefiksów."""


class _Wezel:
    __slots__ = ("dzieci", "koniec", "ile")

    def __init__(self):
        self.dzieci = {}
        self.koniec = False  # czy w tym węźle kończy się dodane słowo
        self.ile = 0  # ile słów przechodzi przez ten węzeł, czyli ma ten prefiks


class SlownikPrefiksow:
    # Drzewo prefiksowe (trie). Każdy węzeł to jeden prefiks, krawędzie to litery. W węźle trzymam
    # licznik słów z tym prefiksem, więc ile_z_prefiksem to zejście po L literach i odczyt licznika.
    # Czas O(L) na każdą operację, pamięć O(suma długości słów).

    def __init__(self):
        self.korzen = _Wezel()

    def _zejdz(self, napis):
        w = self.korzen
        for z in napis:
            w = w.dzieci.get(z)
            if w is None:
                return None
        return w

    def dodaj(self, slowo):
        if self.zawiera(slowo):
            return  # zbiór: drugie dodanie nie może podbić liczników
        w = self.korzen
        w.ile += 1
        for z in slowo:
            if z not in w.dzieci:
                w.dzieci[z] = _Wezel()
            w = w.dzieci[z]
            w.ile += 1
        w.koniec = True

    def zawiera(self, slowo):
        w = self._zejdz(slowo)
        return w is not None and w.koniec

    def ile_z_prefiksem(self, prefiks):
        w = self._zejdz(prefiks)
        return 0 if w is None else w.ile
