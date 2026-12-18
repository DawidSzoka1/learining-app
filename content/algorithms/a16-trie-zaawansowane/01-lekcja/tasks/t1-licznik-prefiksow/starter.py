"""Słownik z licznikiem prefiksów. Treść: TRESC.md. Testy: learn task test <id>."""


class SlownikPrefiksow:
    """Zbiór słów z operacjami dodaj, zawiera i ile_z_prefiksem, każda w O(długość słowa)."""

    def __init__(self):
        raise NotImplementedError

    def dodaj(self, slowo):
        raise NotImplementedError

    def zawiera(self, slowo):
        raise NotImplementedError

    def ile_z_prefiksem(self, prefiks):
        raise NotImplementedError
