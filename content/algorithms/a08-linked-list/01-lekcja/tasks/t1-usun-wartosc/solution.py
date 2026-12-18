"""Rozwiązanie wzorcowe: Usuwanie wartości."""


from pomocnicze import Wezel, do_listy, z_listy


def usun_wartosc(glowa, wartosc):
    # Węzeł-wartownik przed głową: usuwanie pierwszego węzła nie jest osobnym przypadkiem.
    # Czas O(n), pamięć O(1).
    atrapa = Wezel(None, glowa)
    poprzedni = atrapa
    while poprzedni.nastepny is not None:
        if poprzedni.nastepny.wartosc == wartosc:
            poprzedni.nastepny = poprzedni.nastepny.nastepny  # nie przesuwamy się: nowy następny też trzeba sprawdzić
        else:
            poprzedni = poprzedni.nastepny
    return atrapa.nastepny
