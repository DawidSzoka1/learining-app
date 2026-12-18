"""Rozwiązanie naiwne (poprawne, ale za wolne): lista wpisów przeglądana przy każdej operacji."""


class Cache:
    def __init__(self, pojemnosc):
        self.pojemnosc = pojemnosc
        self.lista = []  # [klucz, wartosc, rozmiar, wygasa], od najdawniej użytego

    def _wygas(self, teraz):  # O(n) przy każdej operacji
        self.lista = [w for w in self.lista if w[3] is None or w[3] > teraz]

    def _znajdz(self, klucz):  # O(n)
        for i, w in enumerate(self.lista):
            if w[0] == klucz:
                return i
        return -1

    def put(self, klucz, wartosc, rozmiar, teraz, ttl=None):
        self._wygas(teraz)
        i = self._znajdz(klucz)
        if i >= 0:
            self.lista.pop(i)
        if rozmiar > self.pojemnosc:
            return False
        self.lista.append([klucz, wartosc, rozmiar, None if ttl is None else teraz + ttl])
        while sum(w[2] for w in self.lista) > self.pojemnosc:
            self.lista.pop(0)
        return True

    def get(self, klucz, teraz):
        self._wygas(teraz)
        i = self._znajdz(klucz)
        if i < 0:
            return None
        w = self.lista.pop(i)
        self.lista.append(w)
        return w[1]

    def usun(self, klucz, teraz):
        self._wygas(teraz)
        i = self._znajdz(klucz)
        if i < 0:
            return False
        self.lista.pop(i)
        return True

    def zajete(self, teraz):
        self._wygas(teraz)
        return sum(w[2] for w in self.lista)

    def liczba(self, teraz):
        self._wygas(teraz)
        return len(self.lista)
