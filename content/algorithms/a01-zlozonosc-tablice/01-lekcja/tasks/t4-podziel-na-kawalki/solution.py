"""Rozwiązanie wzorcowe: Dzielenie tekstu na kawałki z nakładką."""


def _odwroc_fragment(lista, lewy, prawy):
    while lewy < prawy:
        lista[lewy], lista[prawy] = (lista[prawy], lista[lewy])
        lewy += 1
        prawy -= 1


def podziel_na_kawalki(tokeny, rozmiar, nakladka):
    # Start przesuwa się o krok = rozmiar - nakladka; kończymy, gdy kawałek sięgnął końca listy.
    # Czas O(n * rozmiar / krok) (łączna długość kawałków), pamięć O(to samo) na wynik.
    krok = rozmiar - nakladka
    kawalki = []
    start = 0
    while start < len(tokeny):
        kawalki.append(tokeny[start:start + rozmiar])
        if start + rozmiar >= len(tokeny):
            break
        start += krok
    return kawalki
