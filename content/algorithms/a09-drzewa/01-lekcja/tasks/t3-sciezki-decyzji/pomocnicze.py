"""Gotowe klasy i funkcje do zadania (nie zmieniaj)."""
from collections import deque


class Wezel:

    def __init__(self, wartosc, lewy=None, prawy=None):
        self.wartosc = wartosc
        self.lewy = lewy
        self.prawy = prawy

    def __repr__(self):
        return f'Wezel({self.wartosc!r})'


def z_poziomow(lista):
    """Zbuduj drzewo z listy wartości podanych poziomami (None = brak dziecka). Zwraca korzeń albo None."""
    if not lista or lista[0] is None:
        return None
    korzen = Wezel(lista[0])
    kolejka = deque([korzen])
    i = 1
    while kolejka and i < len(lista):
        wezel = kolejka.popleft()
        if lista[i] is not None:
            wezel.lewy = Wezel(lista[i])
            kolejka.append(wezel.lewy)
        i += 1
        if i < len(lista) and lista[i] is not None:
            wezel.prawy = Wezel(lista[i])
            kolejka.append(wezel.prawy)
        i += 1
    return korzen
