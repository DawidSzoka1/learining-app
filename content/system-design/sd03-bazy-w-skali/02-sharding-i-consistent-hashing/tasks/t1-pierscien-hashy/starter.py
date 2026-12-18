"""Pierścień consistent hashing. Treść: TRESC.md. Testy: learn task test <id>."""
import hashlib


def pozycja(tekst):
    """Pozycja tekstu na pierścieniu: liczba od 0 do 2**32 - 1. Tej funkcji nie zmieniaj."""
    return int(hashlib.md5(tekst.encode()).hexdigest(), 16) % 2**32


class Pierscien:
    def __init__(self, repliki=100):
        """Pusty pierścień. Każdy węzeł dostanie `repliki` punktów (wirtualnych węzłów)."""
        raise NotImplementedError

    def dodaj(self, wezel):
        """Dodaj węzeł o podanej nazwie. Jeśli już jest, nic nie rób."""
        raise NotImplementedError

    def usun(self, wezel):
        """Usuń węzeł. Jeśli go nie ma, nic nie rób."""
        raise NotImplementedError

    def wezel_dla(self, klucz):
        """Zwróć nazwę węzła odpowiedzialnego za klucz albo None, gdy pierścień jest pusty."""
        raise NotImplementedError
