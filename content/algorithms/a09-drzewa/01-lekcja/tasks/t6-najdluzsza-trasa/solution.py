"""Rozwiązanie wzorcowe: Najdłuższa trasa w sieci."""


from collections import deque
from pomocnicze import Wezel, z_poziomow


def najdluzsza_trasa(korzen):
    # Postorder: funkcja pomocnicza zwraca wysokość poddrzewa (w węzłach), a po drodze sprawdza
    # trasę "przez ten węzeł": wysokość lewego + wysokość prawego poddrzewa.
    # Czas O(n), pamięć O(h).
    najlepsza = 0

    def wysokosc(wezel):
        nonlocal najlepsza
        if wezel is None:
            return 0
        lewa = wysokosc(wezel.lewy)
        prawa = wysokosc(wezel.prawy)
        najlepsza = max(najlepsza, lewa + prawa)
        return 1 + max(lewa, prawa)

    wysokosc(korzen)
    return najlepsza
