"""Rozwiązanie wzorcowe: Wspólny przełożony."""


from collections import deque
from pomocnicze import Wezel, z_poziomow


def wspolny_przelozony(korzen, a, b):
    # Postorder: poddrzewo zgłasza, czy zawiera a i czy zawiera b. Pierwszy węzeł (licząc od dołu),
    # którego poddrzewo zawiera oba numery, jest odpowiedzią.
    # Czas O(n), pamięć O(h).
    wynik = None

    def szukaj(wezel):
        nonlocal wynik
        if wezel is None:
            return False, False
        lewy_a, lewy_b = szukaj(wezel.lewy)
        prawy_a, prawy_b = szukaj(wezel.prawy)
        ma_a = lewy_a or prawy_a or wezel.wartosc == a
        ma_b = lewy_b or prawy_b or wezel.wartosc == b
        if ma_a and ma_b and wynik is None:
            wynik = wezel.wartosc
        return ma_a, ma_b

    szukaj(korzen)
    return wynik
