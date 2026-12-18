"""Dekorator ponawiający wywołanie. Treść: README.md. Testy: learn task test <id>."""
import time


def ponawiaj(proby=3, wyjatki=(Exception,), przerwa=0.0, czekaj=time.sleep):
    """Dekorator z parametrami: ponawia wywołanie po wyjątkach z krotki `wyjatki`, z rosnącą przerwą."""
    raise NotImplementedError
