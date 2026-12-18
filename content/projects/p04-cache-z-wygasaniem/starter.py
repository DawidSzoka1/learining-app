"""Cache z limitem pamięci i wygasaniem. Treść: TRESC.md. Testy: learn task test p04-cache-z-wygasaniem."""


class Cache:
    def __init__(self, pojemnosc):
        """Pusty cache o pojemności `pojemnosc` bajtów."""
        raise NotImplementedError

    def put(self, klucz, wartosc, rozmiar, teraz, ttl=None):
        """Zapisz wartość (nadpisz istniejącą). Zwróć True, jeśli wpis został zapisany."""
        raise NotImplementedError

    def get(self, klucz, teraz):
        """Zwróć wartość żywego wpisu (i oznacz go jako użyty) albo None."""
        raise NotImplementedError

    def usun(self, klucz, teraz):
        """Usuń żywy wpis. Zwróć True, jeśli był."""
        raise NotImplementedError

    def zajete(self, teraz):
        """Zwróć sumę rozmiarów żywych wpisów."""
        raise NotImplementedError

    def liczba(self, teraz):
        """Zwróć liczbę żywych wpisów."""
        raise NotImplementedError
