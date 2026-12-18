"""Rozwiązanie naiwne (poprawne, ale za wolne): każde zapytanie przegląda cały log od nowa."""


def top_endpointy(logi, k):
    licznik = {}
    for e in logi:
        licznik[e[1]] = licznik.get(e[1], 0) + 1
    pary = list(licznik.items())
    wynik = []
    for _ in range(min(k, len(pary))):  # k razy wybór maksimum: O(k * D)
        najlepszy = min(pary, key=lambda p: (-p[1], p[0]))
        pary.remove(najlepszy)
        wynik.append(najlepszy)
    return wynik


def szczyt_ruchu(logi, w):
    najlepiej, start = 0, logi[0][0]
    for i in range(len(logi)):  # O(n * rozmiar okna)
        ile = 0
        for j in range(i, len(logi)):
            if logi[j][0] > logi[i][0] + w - 1:
                break
            ile += 1
        if ile > najlepiej:
            najlepiej, start = ile, logi[i][0]
    return (najlepiej, start)


def percentyle(logi, p):
    wynik = {}
    for endpoint in {e[1] for e in logi}:  # O(D * n)
        czasy = sorted(e[3] for e in logi if e[1] == endpoint)
        ranga = (p * len(czasy) + 99) // 100
        wynik[endpoint] = czasy[ranga - 1]
    return wynik


def bledy_w_przedzialach(logi, zapytania):
    # O(n * q)
    return [sum(1 for e in logi if e[2] >= 500 and od <= e[0] <= do) for od, do in zapytania]
