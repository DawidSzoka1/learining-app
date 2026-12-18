"""Rozwiązanie wzorcowe: Wszystkie zestawy flag."""


def zestawy_flag(flagi):
    # Dla każdej flagi dwie decyzje: bez niej albo z nią. Drzewo decyzji ma 2^n liści.
    # Czas O(2^n * n) (kopiowanie każdego zestawu), pamięć O(n) poza wynikiem.
    wynik = []
    zestaw = []

    def idz(i):
        if i == len(flagi):
            wynik.append(list(zestaw))
            return
        idz(i + 1)                 # flaga wyłączona
        zestaw.append(flagi[i])    # flaga włączona
        idz(i + 1)
        zestaw.pop()

    idz(0)
    return wynik
