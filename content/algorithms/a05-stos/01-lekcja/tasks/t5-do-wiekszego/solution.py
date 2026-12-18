"""Rozwiązanie wzorcowe: Kiedy będzie wolniej."""


def do_wiekszego(czasy):
    # Stos indeksów minut, które jeszcze czekają na większą wartość. Wartości na stosie
    # nie rosną od dołu do góry (stos monotoniczny). Nowa wartość zdejmuje wszystkie mniejsze
    # i dla nich zapisuje odpowiedź. Każdy indeks wchodzi i schodzi raz.
    # Czas O(n), pamięć O(n).
    wynik = [0] * len(czasy)
    stos = []
    for i, wartosc in enumerate(czasy):
        while stos and czasy[stos[-1]] < wartosc:
            j = stos.pop()
            wynik[j] = i - j
        stos.append(i)
    return wynik
