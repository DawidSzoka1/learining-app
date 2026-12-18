"""Rozwiązanie wzorcowe: Odtwórz adresy IP."""


def adresy_ip(cyfry):
    # Cztery decyzje: ile cyfr (1-3) wziąć na kolejną część. Przycinanie: odrzucamy złą część od razu
    # i kończymy, gdy zostało za mało albo za dużo cyfr na pozostałe części.
    # Czas O(3^4) = O(1), bo wejście ma najwyżej 12 cyfr; pamięć O(1).
    wynik = []
    czesci = []

    def poprawna(czesc):
        return czesc == "0" or (czesc[0] != "0" and int(czesc) <= 255)

    def idz(start):
        zostalo_czesci = 4 - len(czesci)
        zostalo_cyfr = len(cyfry) - start
        if zostalo_czesci == 0:
            if zostalo_cyfr == 0:
                wynik.append(".".join(czesci))
            return
        if not (zostalo_czesci <= zostalo_cyfr <= 3 * zostalo_czesci):
            return
        for dlugosc in range(1, 4):
            czesc = cyfry[start:start + dlugosc]
            if len(czesc) < dlugosc:
                break
            if not poprawna(czesc):
                continue
            czesci.append(czesc)
            idz(start + dlugosc)
            czesci.pop()

    idz(0)
    return wynik
