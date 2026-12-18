"""Rozwiązanie wzorcowe: Przestawione słowo w tekście."""



def pozycje_anagramow(tekst, wzor):
    # Stałe okno o długości wzoru i licznik liter okna. Przy przesunięciu: +1 dla litery, która
    # wchodzi, -1 dla litery, która wychodzi. Porównanie słowników kosztuje O(rozmiar alfabetu).
    # Czas O(n · A), dla stałego alfabetu O(n); pamięć O(A).
    m = len(wzor)
    if m > len(tekst):
        return []
    potrzebne = {}
    for znak in wzor:
        potrzebne[znak] = potrzebne.get(znak, 0) + 1
    okno = {}
    wynik = []
    for prawo, znak in enumerate(tekst):
        okno[znak] = okno.get(znak, 0) + 1
        if prawo >= m:
            stary = tekst[prawo - m]
            okno[stary] -= 1
            if okno[stary] == 0:
                del okno[stary]
        if prawo >= m - 1 and okno == potrzebne:
            wynik.append(prawo - m + 1)
    return wynik
