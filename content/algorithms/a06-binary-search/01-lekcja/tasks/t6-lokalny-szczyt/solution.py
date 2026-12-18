"""Rozwiązanie wzorcowe: Lokalny szczyt."""


def lokalny_szczyt(odczyty):
    # Jeśli odczyty[srodek] < odczyty[srodek + 1], to idąc w prawo "pod górę" musimy trafić
    # na szczyt (najpóźniej na końcu listy, bo za nim jest minus nieskończoność). W przeciwnym
    # razie szczyt jest w [lewo, srodek].
    # Czas O(log n), pamięć O(1).
    lewo, prawo = 0, len(odczyty) - 1
    while lewo < prawo:
        srodek = (lewo + prawo) // 2
        if odczyty[srodek] < odczyty[srodek + 1]:
            lewo = srodek + 1
        else:
            prawo = srodek
    return lewo
