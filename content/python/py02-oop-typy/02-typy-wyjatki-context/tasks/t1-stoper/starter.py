"""Stoper: context manager z pomiarem czasu. Treść: README.md. Testy: learn task test <id>."""
import time


class Stoper:
    """Mierzy czas bloku with. Wynik w atrybucie czas, opcjonalnie dopisywany do słownika pomiary."""

    def __init__(self, nazwa=None, pomiary=None, zegar=time.perf_counter):
        raise NotImplementedError

    def __enter__(self):
        raise NotImplementedError

    def __exit__(self, typ, wartosc, traceback):
        raise NotImplementedError
