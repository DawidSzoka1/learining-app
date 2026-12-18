"""Rozwiązanie wzorcowe: Najdłuższa seria bez powtórek."""



def najdluzsza_seria_roznych(tokeny):
    # Zmienne okno; słownik pamięta ostatni indeks każdej wartości. Gdy wartość jest już w oknie,
    # lewy brzeg przeskakuje tuż za jej poprzednie wystąpienie.
    # Czas O(n), pamięć O(n).
    ostatni = {}
    lewo = 0
    najlepsza = 0
    for prawo, token in enumerate(tokeny):
        if token in ostatni and ostatni[token] >= lewo:
            lewo = ostatni[token] + 1
        ostatni[token] = prawo
        najlepsza = max(najlepsza, prawo - lewo + 1)
    return najlepsza
