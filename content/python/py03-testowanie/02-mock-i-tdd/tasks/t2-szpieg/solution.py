"""Idea: __call__ zapisuje (args, kwargs), a potem rozstrzyga side_effect: None -> return_value, wyjątek ->
raise, funkcja -> jej wynik, w pozostałych przypadkach kolejny element iteratora. Iterator jest tworzony
leniwie i kasowany przy przypisaniu nowego side_effect (stąd property z setterem).
Czas: O(1) na wywołanie, pamięć: O(liczba wywołań)."""


def _czy_wyjatek(x):
    return isinstance(x, BaseException) or (isinstance(x, type) and issubclass(x, BaseException))


class Szpieg:
    def __init__(self, return_value=None, side_effect=None):
        self.return_value = return_value
        self.side_effect = side_effect
        self.wywolania = []

    @property
    def side_effect(self):
        return self._side_effect

    @side_effect.setter
    def side_effect(self, wartosc):
        self._side_effect = wartosc
        self._iterator = None

    def __call__(self, *args, **kwargs):
        self.wywolania.append((args, dict(kwargs)))
        efekt = self._side_effect
        if efekt is None:
            return self.return_value
        if _czy_wyjatek(efekt):
            raise efekt
        if callable(efekt):
            return efekt(*args, **kwargs)
        if self._iterator is None:
            self._iterator = iter(efekt)
        wynik = next(self._iterator)
        if _czy_wyjatek(wynik):
            raise wynik
        return wynik

    @property
    def liczba_wywolan(self):
        return len(self.wywolania)

    def sprawdz_ostatnie(self, *args, **kwargs):
        assert self.wywolania, "szpieg nie był wywołany"
        ostatnie = self.wywolania[-1]
        assert ostatnie == (args, kwargs), f"ostatnie wywołanie: {ostatnie}, oczekiwano: {(args, kwargs)}"

    def sprawdz_raz(self, *args, **kwargs):
        assert len(self.wywolania) == 1, f"liczba wywołań: {len(self.wywolania)}, oczekiwano 1"
        self.sprawdz_ostatnie(*args, **kwargs)

    def resetuj(self):
        self.wywolania.clear()
