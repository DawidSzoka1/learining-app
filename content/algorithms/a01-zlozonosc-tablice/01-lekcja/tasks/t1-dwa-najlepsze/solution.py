"""Rozwiązanie wzorcowe: Dwa najlepsze wyniki."""


def _odwroc_fragment(lista, lewy, prawy):
    while lewy < prawy:
        lista[lewy], lista[prawy] = (lista[prawy], lista[lewy])
        lewy += 1
        prawy -= 1


def dwa_najlepsze(wyniki):
    # Jedno przejście, dwie zmienne: najlepszy i drugi. Nowy rekord spycha dotychczasowego na drugie miejsce.
    # Czas O(n), pamięć O(1).
    pierwszy, drugi = wyniki[0], wyniki[1]
    if drugi > pierwszy:
        pierwszy, drugi = drugi, pierwszy
    for i in range(2, len(wyniki)):
        x = wyniki[i]
        if x > pierwszy:
            pierwszy, drugi = x, pierwszy
        elif x > drugi:
            drugi = x
    return pierwszy, drugi
