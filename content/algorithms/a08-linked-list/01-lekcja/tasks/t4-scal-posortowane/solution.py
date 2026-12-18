"""Rozwiązanie wzorcowe: Łączenie dwóch posortowanych strumieni."""


from pomocnicze import Wezel, do_listy, z_listy


def scal_posortowane(a, b):
    # Wartownik jako początek wyniku; doczepiamy mniejszy z dwóch bieżących węzłów.
    # Przy remisie najpierw a (stabilnie). Resztę dłuższej listy doczepiamy w całości.
    # Czas O(n + m), pamięć O(1).
    atrapa = Wezel(None)
    koniec = atrapa
    while a is not None and b is not None:
        if a.wartosc <= b.wartosc:
            koniec.nastepny = a
            a = a.nastepny
        else:
            koniec.nastepny = b
            b = b.nastepny
        koniec = koniec.nastepny
    koniec.nastepny = a if a is not None else b
    return atrapa.nastepny
