"""Rozwiązanie wzorcowe: Początek danych w buforze cyklicznym."""


def indeks_najmniejszego(bufor):
    # Warunek bufor[i] <= bufor[-1] jest False dla "starszej" części przed zawinięciem
    # i True od najmniejszego elementu do końca. Szukamy pierwszego True.
    # Czas O(log n), pamięć O(1).
    if not bufor:
        return -1
    lewo, prawo = 0, len(bufor) - 1
    while lewo < prawo:
        srodek = (lewo + prawo) // 2
        if bufor[srodek] <= bufor[-1]:
            prawo = srodek
        else:
            lewo = srodek + 1
    return lewo
