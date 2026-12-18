"""Rozwiązanie wzorcowe: Najdłuższy ciąg numerów."""


def najdluzszy_ciag_numerow(numery):
    # Zbiór numerów; liczymy ciąg tylko od jego początku (x - 1 nie ma w zbiorze), więc każdą
    # liczbę odwiedzamy najwyżej dwa razy.
    # Czas O(n), pamięć O(n).
    zbior = set(numery)
    najdluzszy = 0
    for x in zbior:
        if x - 1 in zbior:
            continue
        dlugosc = 1
        while x + dlugosc in zbior:
            dlugosc += 1
        najdluzszy = max(najdluzszy, dlugosc)
    return najdluzszy
