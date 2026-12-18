"""Rozwiązanie wzorcowe: Kroki w logu."""


def czy_kroki_w_kolejnosci(kroki, log):
    # Wskaźnik po krokach przesuwa się, gdy zdarzenie z logu pasuje do bieżącego kroku.
    # Czas O(len(log)), pamięć O(1).
    i = 0
    for zdarzenie in log:
        if i < len(kroki) and zdarzenie == kroki[i]:
            i += 1
    return i == len(kroki)
