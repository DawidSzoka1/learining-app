"""Idea: na wejściu robimy głęboką kopię zawartości (migawkę). Po wyjątku czyścimy ten sam obiekt słownika
i wlewamy do niego migawkę, a wyjątek rzucamy ponownie. Kopia musi być głęboka, bo blok może zmieniać
listy i słowniki zagnieżdżone w środku.
Czas: O(n) na wejściu i przy wycofaniu, pamięć: O(n), gdzie n to rozmiar całej struktury."""
import copy
from contextlib import contextmanager


@contextmanager
def transakcja(slownik):
    migawka = copy.deepcopy(slownik)
    try:
        yield slownik
    except Exception:
        slownik.clear()
        slownik.update(migawka)
        raise
