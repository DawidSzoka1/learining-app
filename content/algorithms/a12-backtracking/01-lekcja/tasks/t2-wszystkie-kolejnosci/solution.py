"""Rozwiązanie wzorcowe: Wszystkie kolejności."""


def wszystkie_kolejnosci(elementy):
    # Na każdej pozycji próbujesz każdy jeszcze nieużyty element.
    # Czas O(n! * n), pamięć O(n) poza wynikiem.
    wynik = []
    kolejnosc = []
    uzyty = [False] * len(elementy)

    def idz():
        if len(kolejnosc) == len(elementy):
            wynik.append(list(kolejnosc))
            return
        for i, element in enumerate(elementy):
            if uzyty[i]:
                continue
            uzyty[i] = True
            kolejnosc.append(element)
            idz()
            kolejnosc.pop()
            uzyty[i] = False

    idz()
    return wynik
