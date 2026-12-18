"""LRU cache jako klasa. Treść: README.md. Testy: learn task test <id>."""


class LRUCache:
    """Cache o stałej pojemności, który wyrzuca wpis najdawniej używany."""

    def __init__(self, pojemnosc):
        raise NotImplementedError

    def get(self, klucz, domyslna=None):
        raise NotImplementedError

    def put(self, klucz, wartosc):
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError

    def __contains__(self, klucz):
        raise NotImplementedError
