"""Gotowe klasy i funkcje do zadania (nie zmieniaj)."""



def do_listy(glowa):
    """Zamień listę węzłów na zwykłą listę Pythona (None daje [])."""
    wynik = []
    while glowa is not None:
        wynik.append(glowa.wartosc)
        glowa = glowa.nastepny
    return wynik


class Wezel:

    def __init__(self, wartosc, nastepny=None):
        self.wartosc = wartosc
        self.nastepny = nastepny

    def __repr__(self):
        return f'Wezel({self.wartosc!r})'


def z_listy(lista):
    """Zbuduj listę węzłów ze zwykłej listy Pythona. Zwraca głowę albo None."""
    glowa = None
    for wartosc in reversed(lista):
        glowa = Wezel(wartosc, glowa)
    return glowa
