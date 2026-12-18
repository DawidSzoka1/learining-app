"""Rozwiązanie wzorcowe: Najlepsza passa."""


def _odwroc_fragment(lista, lewy, prawy):
    while lewy < prawy:
        lista[lewy], lista[prawy] = (lista[prawy], lista[lewy])
        lewy += 1
        prawy -= 1


def najlepsza_passa(zmiany):
    # Algorytm Kadane: najlepszy okres kończący się dzisiaj to dzisiejsza zmiana albo ona plus
    # najlepszy okres kończący się wczoraj (jeśli ten jest dodatni).
    # Czas O(n), pamięć O(1).
    if not zmiany:
        return 0
    biezaca = najlepsza = zmiany[0]
    for i in range(1, len(zmiany)):
        biezaca = max(zmiany[i], biezaca + zmiany[i])
        najlepsza = max(najlepsza, biezaca)
    return najlepsza
