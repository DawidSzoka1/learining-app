"""Idea: deque na elementy i jedna blokada z dwoma warunkami (Condition): `nie_pelna` budzi producentów,
`nie_pusta` budzi konsumentów. wait_for sprawdza warunek w pętli (chroni przed fałszywymi pobudkami)
i zwraca False po upływie timeout. Po put budzimy jednego konsumenta, po get jednego producenta.
Czas: O(1) na operację (bez czekania), pamięć: O(pojemnosc)."""
import threading
from collections import deque


class OgraniczonaKolejka:
    def __init__(self, pojemnosc):
        if pojemnosc < 1:
            raise ValueError("pojemnosc musi być >= 1")
        self._pojemnosc = pojemnosc
        self._elementy = deque()
        self._lock = threading.Lock()
        self._nie_pelna = threading.Condition(self._lock)
        self._nie_pusta = threading.Condition(self._lock)

    def put(self, element, timeout=None):
        with self._nie_pelna:
            if not self._nie_pelna.wait_for(lambda: len(self._elementy) < self._pojemnosc, timeout):
                raise TimeoutError("kolejka pełna")
            self._elementy.append(element)
            self._nie_pusta.notify()

    def get(self, timeout=None):
        with self._nie_pusta:
            if not self._nie_pusta.wait_for(lambda: self._elementy, timeout):
                raise TimeoutError("kolejka pusta")
            element = self._elementy.popleft()
            self._nie_pelna.notify()
            return element

    def __len__(self):
        with self._lock:
            return len(self._elementy)
