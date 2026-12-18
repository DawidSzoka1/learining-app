"""Rozwiązanie wzorcowe: Dobudowa sieci."""


def koszt_dobudowy(n, istniejace, propozycje):
    # Algorytm Kruskala z union-find. Najpierw łączę to, co już istnieje (za darmo). Potem biorę
    # propozycje od najtańszej i buduję tylko te, które łączą dwie różne grupy.
    # Czas O(E log E) na sortowanie, operacje union-find są prawie stałe. Pamięć O(V + E).
    rodzic = list(range(n))
    rozmiar = [1] * n

    def znajdz(x):
        korzen = x
        while rodzic[korzen] != korzen:
            korzen = rodzic[korzen]
        while rodzic[x] != korzen:            # kompresja ścieżki
            rodzic[x], x = korzen, rodzic[x]
        return korzen

    def polacz(a, b):
        a, b = znajdz(a), znajdz(b)
        if a == b:
            return False
        if rozmiar[a] < rozmiar[b]:
            a, b = b, a
        rodzic[b] = a                          # mniejsze drzewo pod większe
        rozmiar[a] += rozmiar[b]
        return True

    grupy = n
    for a, b in istniejace:
        if polacz(a, b):
            grupy -= 1
    koszt = 0
    for a, b, c in sorted(propozycje, key=lambda p: p[2]):
        if grupy == 1:
            break
        if polacz(a, b):
            grupy -= 1
            koszt += c
    return koszt if grupy == 1 else -1
