"""Rejestr z szybkim minimum. Treść: TRESC.md. Testy: learn task test <id>."""


class Rejestr:
    """Pomiary z metodami dodaj, usun_ostatni, ostatni i minimum, każda w O(1)."""

    def __init__(self):
        raise NotImplementedError

    def dodaj(self, x):
        raise NotImplementedError

    def usun_ostatni(self):
        raise NotImplementedError

    def ostatni(self):
        raise NotImplementedError

    def minimum(self):
        raise NotImplementedError
