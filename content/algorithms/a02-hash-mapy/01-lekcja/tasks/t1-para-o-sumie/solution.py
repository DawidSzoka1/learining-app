"""Rozwiązanie wzorcowe: Para o zadanej sumie."""


def para_o_sumie(liczby, cel):
    # Słownik wartość -> indeks dla już przejrzanych liczb; dla każdej liczby pytamy o jej dopełnienie.
    # Czas O(n), pamięć O(n).
    widziane = {}
    for j, x in enumerate(liczby):
        brakuje = cel - x
        if brakuje in widziane:
            return widziane[brakuje], j
        widziane[x] = j
    return None
