"""Rozwiązanie wzorcowe: Czas własny funkcji."""


def czas_wlasny(logi):
    # Stos otwartych wywołań: [nazwa, czas_startu, czas_dzieci].
    # Przy końcu wywołania liczymy jego czas własny i dopisujemy jego pełny czas
    # do czasu dzieci rodzica (nowy wierzch stosu).
    # Czas O(n), pamięć O(n).
    wynik = {}
    stos = []
    for nazwa, zdarzenie, czas in logi:
        if zdarzenie == "start":
            stos.append([nazwa, czas, 0])
        else:
            nazwa_otwarta, start, dzieci = stos.pop()
            calosc = czas - start
            wynik[nazwa_otwarta] = wynik.get(nazwa_otwarta, 0) + calosc - dzieci
            if stos:
                stos[-1][2] += calosc
    return wynik
