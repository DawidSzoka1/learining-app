"""Rozwiązanie wzorcowe: Dwa produkty za dokładną kwotę."""


def para_cen(ceny, budzet):
    # Wskaźniki z dwóch końców: za mała suma -> lewy w prawo, za duża -> prawy w lewo. Pierwsza
    # znaleziona para ma najmniejszy możliwy lewy indeks, więc najmniejszą pierwszą cenę.
    # Czas O(n), pamięć O(1).
    lewy, prawy = 0, len(ceny) - 1
    while lewy < prawy:
        suma = ceny[lewy] + ceny[prawy]
        if suma == budzet:
            return ceny[lewy], ceny[prawy]
        if suma < budzet:
            lewy += 1
        else:
            prawy -= 1
    return None
