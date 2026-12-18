"""Rozwiązanie wzorcowe: Seria sukcesów z tolerancją."""



def najdluzsza_seria_z_tolerancja(wyniki, k):
    # Zmienne okno: stanem jest liczba błędów w oknie. Gdy przekroczy k, zwężaj z lewej.
    # Czas O(n), pamięć O(1).
    lewo = 0
    bledy = 0
    najlepsza = 0
    for prawo, sukces in enumerate(wyniki):
        if not sukces:
            bledy += 1
        while bledy > k:
            if not wyniki[lewo]:
                bledy -= 1
            lewo += 1
        najlepsza = max(najlepsza, prawo - lewo + 1)
    return najlepsza
