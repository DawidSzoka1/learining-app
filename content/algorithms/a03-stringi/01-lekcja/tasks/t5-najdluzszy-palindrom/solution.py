"""Rozwiązanie wzorcowe: Najdłuższy fragment lustrzany."""


def najdluzszy_palindrom(tekst):
    # Rozszerzanie od środka: 2n - 1 środków (znak albo przerwa między znakami). Środki idą od lewej,
    # a wynik zmieniamy tylko na ściśle dłuższy, więc przy remisie zostaje najwcześniejszy.
    # Czas O(n^2), pamięć O(1) poza wynikiem.
    def rozszerz(lewy, prawy):
        while lewy >= 0 and prawy < len(tekst) and tekst[lewy] == tekst[prawy]:
            lewy -= 1
            prawy += 1
        return lewy + 1, prawy  # fragment tekst[lewy + 1:prawy]

    najlepszy_start, najlepszy_koniec = 0, 0
    for i in range(len(tekst)):
        for start, koniec in (rozszerz(i, i), rozszerz(i, i + 1)):
            if koniec - start > najlepszy_koniec - najlepszy_start:
                najlepszy_start, najlepszy_koniec = start, koniec
    return tekst[najlepszy_start:najlepszy_koniec]
