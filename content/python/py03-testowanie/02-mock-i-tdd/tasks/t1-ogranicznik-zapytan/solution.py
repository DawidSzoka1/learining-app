"""Idea: dla każdego klucza kolejka (deque) czasów przyjętych zapytań, od najstarszego. Przed decyzją usuwamy
z lewej strony czasy, które wypadły z okna (t - s >= okno). Zostaje najwyżej `limit` wpisów, bo dopisujemy tylko
wtedy, gdy jest ich mniej. Zegar jest wstrzykiwany, więc testy sterują czasem bez czekania.
Czas: zamortyzowane O(1) na wywołanie (każdy wpis raz dopisany i raz usunięty), pamięć: O(limit) na klucz."""
import time
from collections import defaultdict, deque


class Ogranicznik:
    def __init__(self, limit, okno_s, zegar=time.monotonic):
        if limit < 1:
            raise ValueError("limit musi być >= 1")
        if okno_s <= 0:
            raise ValueError("okno_s musi być > 0")
        self._limit = limit
        self._okno = okno_s
        self._zegar = zegar
        self._przyjete = defaultdict(deque)

    def _wyczysc(self, klucz, teraz):
        kolejka = self._przyjete[klucz]
        while kolejka and teraz - kolejka[0] >= self._okno:
            kolejka.popleft()
        return kolejka

    def pozwol(self, klucz):
        teraz = self._zegar()
        kolejka = self._wyczysc(klucz, teraz)
        if len(kolejka) < self._limit:
            kolejka.append(teraz)
            return True
        return False

    def pozostalo(self, klucz):
        teraz = self._zegar()
        return self._limit - len(self._wyczysc(klucz, teraz))
