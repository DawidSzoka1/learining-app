"""Rozwiązanie wzorcowe: Największy zbiornik."""


def najwiekszy_zbiornik(wysokosci):
    # Wskaźniki z dwóch końców; przesuwamy niższą ścianę, bo z nią żaden węższy zbiornik nie będzie większy.
    # Czas O(n), pamięć O(1).
    lewy, prawy = 0, len(wysokosci) - 1
    najlepsza = 0
    while lewy < prawy:
        pojemnosc = (prawy - lewy) * min(wysokosci[lewy], wysokosci[prawy])
        najlepsza = max(najlepsza, pojemnosc)
        if wysokosci[lewy] < wysokosci[prawy]:
            lewy += 1
        else:
            prawy -= 1
    return najlepsza
