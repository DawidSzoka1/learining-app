"""Rozwiązanie wzorcowe: Największa grupa po każdym połączeniu."""


def najwieksza_grupa(n, polaczenia):
    # Union-find z kompresją ścieżek i łączeniem według rozmiaru. Rozmiar grupy trzymam w jej korzeniu,
    # więc po każdym udanym łączeniu wystarczy porównać nowy rozmiar z dotychczasowym maksimum.
    # Czas O((n + q) · α(n)), czyli prawie liniowy. Pamięć O(n) plus wynik.
    rodzic = list(range(n))
    rozmiar = [1] * n

    def znajdz(x):
        korzen = x
        while rodzic[korzen] != korzen:
            korzen = rodzic[korzen]
        while rodzic[x] != korzen:
            rodzic[x], x = korzen, rodzic[x]
        return korzen

    wyniki = []
    najwieksza = 1
    for a, b in polaczenia:
        a, b = znajdz(a), znajdz(b)
        if a != b:
            if rozmiar[a] < rozmiar[b]:
                a, b = b, a
            rodzic[b] = a
            rozmiar[a] += rozmiar[b]
            if rozmiar[a] > najwieksza:
                najwieksza = rozmiar[a]
        wyniki.append(najwieksza)
    return wyniki
