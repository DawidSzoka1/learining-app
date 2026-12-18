"""Rozwiązanie wzorcowe: Kwadraty w kolejności."""


def kwadraty_rosnaco(liczby):
    # Największy kwadrat jest na jednym z końców; wypełniamy wynik od tyłu.
    # Czas O(n), pamięć O(n) na wynik.
    wynik = [0] * len(liczby)
    lewy, prawy = 0, len(liczby) - 1
    for pozycja in range(len(liczby) - 1, -1, -1):
        if abs(liczby[lewy]) > abs(liczby[prawy]):
            wynik[pozycja] = liczby[lewy] * liczby[lewy]
            lewy += 1
        else:
            wynik[pozycja] = liczby[prawy] * liczby[prawy]
            prawy -= 1
    return wynik
