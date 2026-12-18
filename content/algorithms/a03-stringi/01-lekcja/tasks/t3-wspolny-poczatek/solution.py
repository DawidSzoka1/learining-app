"""Rozwiązanie wzorcowe: Wspólny początek ścieżek."""


def wspolny_poczatek(sciezki):
    # Pozycja po pozycji porównujemy znak pierwszej ścieżki z pozostałymi; pierwsza różnica kończy.
    # Czas O(S), S to łączna długość ścieżek; pamięć O(1) poza wynikiem.
    if not sciezki:
        return ""
    pierwsza = sciezki[0]
    for i, znak in enumerate(pierwsza):
        for sciezka in sciezki:
            if i >= len(sciezka) or sciezka[i] != znak:
                return pierwsza[:i]
    return pierwsza
