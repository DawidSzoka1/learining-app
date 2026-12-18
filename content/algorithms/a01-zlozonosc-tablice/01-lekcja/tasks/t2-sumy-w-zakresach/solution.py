"""Rozwiązanie wzorcowe: Suma tokenów w zakresie."""


def _odwroc_fragment(lista, lewy, prawy):
    while lewy < prawy:
        lista[lewy], lista[prawy] = (lista[prawy], lista[lewy])
        lewy += 1
        prawy -= 1


def sumy_w_zakresach(dlugosci, pytania):
    # Prefix sums: prefiks[i] to suma pierwszych i elementów, więc suma a..b to prefiks[b + 1] - prefiks[a].
    # Czas O(n + p), pamięć O(n) na prefiksy (plus wynik).
    prefiks = [0]
    for dlugosc in dlugosci:
        prefiks.append(prefiks[-1] + dlugosc)
    return [prefiks[b + 1] - prefiks[a] for a, b in pytania]
