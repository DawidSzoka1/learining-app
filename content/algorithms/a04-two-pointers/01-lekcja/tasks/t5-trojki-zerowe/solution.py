"""Rozwiązanie wzorcowe: Trójki o sumie zero."""


def trojki_zerowe(liczby):
    # Sortowanie, potem dla każdego pierwszego elementu szukanie pary dwoma wskaźnikami.
    # Powtórzone wartości pomijamy, więc każda trójka pojawia się raz i od razu w porządku rosnącym.
    # Czas O(n^2), pamięć O(n) na posortowaną kopię.
    liczby = sorted(liczby)
    wynik = []
    for i in range(len(liczby) - 2):
        if i > 0 and liczby[i] == liczby[i - 1]:
            continue
        lewy, prawy = i + 1, len(liczby) - 1
        while lewy < prawy:
            suma = liczby[i] + liczby[lewy] + liczby[prawy]
            if suma < 0:
                lewy += 1
            elif suma > 0:
                prawy -= 1
            else:
                wynik.append((liczby[i], liczby[lewy], liczby[prawy]))
                lewy += 1
                prawy -= 1
                while lewy < prawy and liczby[lewy] == liczby[lewy - 1]:
                    lewy += 1
    return wynik
