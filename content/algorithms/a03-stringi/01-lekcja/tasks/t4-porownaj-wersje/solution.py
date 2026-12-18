"""Rozwiązanie wzorcowe: Porównanie wersji."""


def porownaj_wersje(a, b):
    # Części jako liczby; krótszą wersję dopełniamy zerami.
    # Czas O(len(a) + len(b)), pamięć O(liczba części).
    czesci_a = [int(x) for x in a.split(".")]
    czesci_b = [int(x) for x in b.split(".")]
    for i in range(max(len(czesci_a), len(czesci_b))):
        x = czesci_a[i] if i < len(czesci_a) else 0
        y = czesci_b[i] if i < len(czesci_b) else 0
        if x != y:
            return -1 if x < y else 1
    return 0
