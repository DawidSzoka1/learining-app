"""Rozwiązanie wzorcowe: Grupowanie anagramów."""


def grupuj_anagramy(slowa):
    # Klucz grupy: litery słowa posortowane. dict zachowuje kolejność wstawiania, więc grupy idą
    # w kolejności pierwszego wystąpienia.
    # Czas O(n * L log L), L to długość słowa; pamięć O(n * L).
    grupy = {}
    for slowo in slowa:
        klucz = "".join(sorted(slowo))
        grupy.setdefault(klucz, []).append(slowo)
    return list(grupy.values())
