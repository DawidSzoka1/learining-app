"""Poprawne, ale wolne: przy każdym wywołaniu przegląda całą historię (O(n) na wywołanie)."""
import time


class Ogranicznik:
    def __init__(self, limit, okno_s, zegar=time.monotonic):
        if limit < 1 or okno_s <= 0:
            raise ValueError
        self.limit, self.okno, self.zegar, self.log = limit, okno_s, zegar, {}

    def _ile(self, klucz, t):
        return sum(1 for s in self.log.get(klucz, []) if t - s < self.okno)

    def pozwol(self, klucz):
        t = self.zegar()
        if self._ile(klucz, t) < self.limit:
            self.log.setdefault(klucz, []).append(t)
            return True
        return False

    def pozostalo(self, klucz):
        return self.limit - self._ile(klucz, self.zegar())
