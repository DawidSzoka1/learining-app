"""Poprawne, ale wolne: kolejność użycia w zwykłej liście, więc każde użycie klucza to O(n)."""


class LRUCache:
    def __init__(self, pojemnosc):
        if pojemnosc < 1:
            raise ValueError("pojemność musi być dodatnia")
        self._pojemnosc = pojemnosc
        self._dane = {}
        self._kolejnosc = []

    def _uzyj(self, klucz):
        if klucz in self._dane:
            self._kolejnosc.remove(klucz)
        self._kolejnosc.append(klucz)

    def get(self, klucz, domyslna=None):
        if klucz not in self._dane:
            return domyslna
        self._uzyj(klucz)
        return self._dane[klucz]

    def put(self, klucz, wartosc):
        if klucz not in self._dane and len(self._dane) >= self._pojemnosc:
            del self._dane[self._kolejnosc.pop(0)]
        self._uzyj(klucz)
        self._dane[klucz] = wartosc

    def __len__(self):
        return len(self._dane)

    def __contains__(self, klucz):
        return klucz in self._dane
