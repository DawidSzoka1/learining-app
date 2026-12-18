"""Idea: OrderedDict pamięta kolejność kluczy i potrafi w O(1) przenieść klucz na koniec (move_to_end)
oraz zdjąć klucz z początku (popitem(last=False)). Koniec słownika = ostatnio używane, początek = najdawniej.
(Pod spodem to hash mapa plus lista dwukierunkowa, czyli to, co na rozmowie buduje się ręcznie.)
Czas: O(1) średnio na operację, pamięć: O(pojemność)."""

from collections import OrderedDict


class LRUCache:
    def __init__(self, pojemnosc):
        if pojemnosc < 1:
            raise ValueError("pojemność musi być dodatnia")
        self._pojemnosc = pojemnosc
        self._dane = OrderedDict()

    def get(self, klucz, domyslna=None):
        if klucz not in self._dane:
            return domyslna
        self._dane.move_to_end(klucz)
        return self._dane[klucz]

    def put(self, klucz, wartosc):
        if klucz in self._dane:
            self._dane.move_to_end(klucz)
        elif len(self._dane) >= self._pojemnosc:
            self._dane.popitem(last=False)
        self._dane[klucz] = wartosc

    def __len__(self):
        return len(self._dane)

    def __contains__(self, klucz):
        return klucz in self._dane
