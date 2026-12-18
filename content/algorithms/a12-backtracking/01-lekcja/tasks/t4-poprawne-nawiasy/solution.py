"""Rozwiązanie wzorcowe: Poprawne nawiasy."""


def poprawne_nawiasy(n):
    # "(" wolno dopisać, dopóki otwartych jest mniej niż n; ")" tylko, gdy zamkniętych jest mniej niż
    # otwartych. Każdy rozpoczęty napis da się więc dokończyć.
    # Czas O(C_n * n), gdzie C_n to n-ta liczba Catalana (liczba wyników), pamięć O(n) poza wynikiem.
    wynik = []
    napis = []

    def idz(otwarte, zamkniete):
        if len(napis) == 2 * n:
            wynik.append("".join(napis))
            return
        if otwarte < n:
            napis.append("(")
            idz(otwarte + 1, zamkniete)
            napis.pop()
        if zamkniete < otwarte:
            napis.append(")")
            idz(otwarte, zamkniete + 1)
            napis.pop()

    idz(0, 0)
    return wynik
