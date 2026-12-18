"""Idea: __enter__ zapamiętuje wskazanie zegara, __exit__ liczy różnicę. __exit__ wykonuje się zawsze,
także po wyjątku, i zwraca None (wartość fałszywa), więc wyjątek nie jest tłumiony.
Zegar jest wstrzykiwany jako argument, dzięki czemu testy nie zależą od prawdziwego czasu.
Czas: O(1), pamięć: O(1) na pomiar."""
import time


class Stoper:
    def __init__(self, nazwa=None, pomiary=None, zegar=time.perf_counter):
        self.nazwa = nazwa
        self.czas = None
        self._pomiary = pomiary
        self._zegar = zegar
        self._start = None

    def __enter__(self):
        self.czas = None
        self._start = self._zegar()
        return self

    def __exit__(self, typ, wartosc, traceback):
        self.czas = self._zegar() - self._start
        if self._pomiary is not None:
            self._pomiary.setdefault(self.nazwa, []).append(self.czas)
        return None
