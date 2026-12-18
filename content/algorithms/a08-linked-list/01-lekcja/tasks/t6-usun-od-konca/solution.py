"""Rozwiązanie wzorcowe: Usuwanie od końca."""


from pomocnicze import Wezel, do_listy, z_listy


def usun_od_konca(glowa, k):
    # Dwa wskaźniki z odstępem k: gdy przedni dojdzie do końca, tylny stoi tuż przed węzłem
    # do usunięcia. Wartownik obsługuje usunięcie głowy. Gdy lista jest krótsza niż k, przedni
    # skończy się wcześniej i lista zostaje bez zmian.
    # Czas O(n), jedno przejście; pamięć O(1).
    if k < 1:
        return glowa
    atrapa = Wezel(None, glowa)
    przedni = atrapa
    for _ in range(k):
        przedni = przedni.nastepny
        if przedni is None:
            return glowa
    tylny = atrapa
    while przedni.nastepny is not None:
        przedni = przedni.nastepny
        tylny = tylny.nastepny
    tylny.nastepny = tylny.nastepny.nastepny
    return atrapa.nastepny
