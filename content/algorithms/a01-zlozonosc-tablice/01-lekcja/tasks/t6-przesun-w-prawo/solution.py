"""Rozwiązanie wzorcowe: Przesunięcie listy."""


def _odwroc_fragment(lista, lewy, prawy):
    while lewy < prawy:
        lista[lewy], lista[prawy] = (lista[prawy], lista[lewy])
        lewy += 1
        prawy -= 1


def przesun_w_prawo(lista, k):
    # Trzy odwrócenia: całość, potem pierwsze k, potem reszta. Najpierw k % n, bo pełny obrót nic nie zmienia.
    # Czas O(n), pamięć O(1).
    n = len(lista)
    if n == 0:
        return
    k %= n
    if k == 0:
        return
    _odwroc_fragment(lista, 0, n - 1)
    _odwroc_fragment(lista, 0, k - 1)
    _odwroc_fragment(lista, k, n - 1)
