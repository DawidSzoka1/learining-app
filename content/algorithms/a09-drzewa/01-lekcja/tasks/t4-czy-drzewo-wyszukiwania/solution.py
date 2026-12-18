"""Rozwiązanie wzorcowe: Czy to poprawne drzewo wyszukiwania."""


from collections import deque
from pomocnicze import Wezel, z_poziomow


def czy_drzewo_wyszukiwania(korzen):
    # Każdy węzeł dostaje od przodków przedział (dol, gora), w którym musi się zmieścić.
    # Czas O(n), pamięć O(h).
    def sprawdz(wezel, dol, gora):
        if wezel is None:
            return True
        if dol is not None and wezel.wartosc <= dol:
            return False
        if gora is not None and wezel.wartosc >= gora:
            return False
        return sprawdz(wezel.lewy, dol, wezel.wartosc) and sprawdz(wezel.prawy, wezel.wartosc, gora)

    return sprawdz(korzen, None, None)
