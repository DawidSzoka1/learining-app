"""Wersja jako klucz słownika. Treść: README.md. Testy: learn task test <id>."""


class Wersja:
    """Niemutowalna wersja major.minor.patch: porównywalna, sortowalna, hashowalna."""

    def __init__(self, major, minor, patch):
        raise NotImplementedError

    @classmethod
    def z_napisu(cls, napis):
        """Zwróć Wersja z napisu 'major.minor.patch' albo rzuć ValueError."""
        raise NotImplementedError
