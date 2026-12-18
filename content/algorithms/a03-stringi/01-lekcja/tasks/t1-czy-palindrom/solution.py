"""Rozwiązanie wzorcowe: Palindrom mimo znaków."""


def czy_palindrom(tekst):
    # Dwa indeksy z obu końców; pomijamy znaki, które nie są literą ani cyfrą.
    # Czas O(n), pamięć O(1).
    lewy, prawy = 0, len(tekst) - 1
    while lewy < prawy:
        if not tekst[lewy].isalnum():
            lewy += 1
        elif not tekst[prawy].isalnum():
            prawy -= 1
        elif tekst[lewy].lower() != tekst[prawy].lower():
            return False
        else:
            lewy += 1
            prawy -= 1
    return True
