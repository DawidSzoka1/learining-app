"""Ogranicznik zapytań z wstrzykiwanym zegarem. Treść: README.md. Testy: learn task test <id>."""
import time


class Ogranicznik:
    def __init__(self, limit, okno_s, zegar=time.monotonic):
        raise NotImplementedError

    def pozwol(self, klucz):
        """True, jeśli zapytanie mieści się w limicie (i wtedy je zapisuje), inaczej False."""
        raise NotImplementedError

    def pozostalo(self, klucz):
        """Ile zapytań klucz może jeszcze wykonać teraz (bez zapisywania)."""
        raise NotImplementedError
