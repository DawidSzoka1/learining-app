"""Idea: cała wartość obiektu to krotka (major, minor, patch). Równość, hash i porządek delegujemy
do tej krotki, więc kontrakt „równe obiekty mają równy hash” jest spełniony automatycznie.
Niemutowalność: pola są ukryte za property bez settera, a __slots__ blokuje dopisywanie nowych atrybutów.
Czas każdej operacji: O(1), pamięć: O(1)."""

from functools import total_ordering


@total_ordering
class Wersja:
    __slots__ = ("_czesci",)

    def __init__(self, major, minor, patch):
        object.__setattr__(self, "_czesci", (major, minor, patch))

    def __setattr__(self, nazwa, wartosc):
        raise AttributeError("Wersja jest niemutowalna")

    @classmethod
    def z_napisu(cls, napis):
        czesci = napis.split(".")
        if len(czesci) != 3 or not all(c.isascii() and c.isdigit() for c in czesci):
            raise ValueError(f"niepoprawna wersja: {napis!r}")
        return cls(*(int(c) for c in czesci))

    @property
    def major(self):
        return self._czesci[0]

    @property
    def minor(self):
        return self._czesci[1]

    @property
    def patch(self):
        return self._czesci[2]

    def __eq__(self, inna):
        if not isinstance(inna, Wersja):
            return NotImplemented
        return self._czesci == inna._czesci

    def __lt__(self, inna):
        if not isinstance(inna, Wersja):
            return NotImplemented
        return self._czesci < inna._czesci

    def __hash__(self):
        return hash(self._czesci)

    def __repr__(self):
        return f"Wersja({self.major}, {self.minor}, {self.patch})"

    def __str__(self):
        return f"{self.major}.{self.minor}.{self.patch}"
