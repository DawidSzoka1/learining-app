"""Rozwiązanie wzorcowe: Usuń duplikaty z posortowanej listy."""


def _odwroc_fragment(lista, lewy, prawy):
    while lewy < prawy:
        lista[lewy], lista[prawy] = (lista[prawy], lista[lewy])
        lewy += 1
        prawy -= 1


def usun_duplikaty(lista):
    # Dwa indeksy: `zapis` wskazuje miejsce na kolejną unikalną wartość, pętla czyta wszystkie.
    # Czas O(n), pamięć O(1).
    if not lista:
        return 0
    zapis = 1
    for i in range(1, len(lista)):
        if lista[i] != lista[zapis - 1]:
            lista[zapis] = lista[i]
            zapis += 1
    return zapis
