"""Rozwiązanie wzorcowe: Kolejność wdrożenia."""


from collections import defaultdict, deque


def _lista_sasiedztwa(polaczenia):
    sasiedzi = defaultdict(list)
    for a, b in polaczenia:
        sasiedzi[a].append(b)
        sasiedzi[b].append(a)
    return sasiedzi


def kolejnosc_wdrozenia(zaleznosci):
    # Algorytm Kahna: licznik niewdrożonych zależności dla każdej usługi; do kolejki trafiają
    # usługi z licznikiem 0. Jeśli nie uda się wdrożyć wszystkich, w grafie jest cykl.
    # Czas O(V + E), pamięć O(V + E).
    brakuje = {usluga: len(lista) for usluga, lista in zaleznosci.items()}
    odblokowuje = defaultdict(list)
    for usluga, lista in zaleznosci.items():
        for wczesniej in lista:
            odblokowuje[wczesniej].append(usluga)
    kolejka = deque(usluga for usluga, ile in brakuje.items() if ile == 0)
    wynik = []
    while kolejka:
        usluga = kolejka.popleft()
        wynik.append(usluga)
        for nastepna in odblokowuje[usluga]:
            brakuje[nastepna] -= 1
            if brakuje[nastepna] == 0:
                kolejka.append(nastepna)
    return wynik if len(wynik) == len(zaleznosci) else []
