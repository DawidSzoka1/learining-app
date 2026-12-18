"""Wolne rozwiązanie: porównuje wzorzec z każdym dodanym słowem, O(n · L) na zapytanie."""


class SlownikWzorcow:
    def __init__(self):
        self.slowa = []

    def dodaj(self, slowo):
        self.slowa.append(slowo)

    def pasuje(self, wzorzec):
        for s in self.slowa:
            if len(s) == len(wzorzec) and all(w == "." or w == z for w, z in zip(wzorzec, s)):
                return True
        return False
