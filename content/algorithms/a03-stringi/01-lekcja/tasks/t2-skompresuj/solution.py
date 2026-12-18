"""Rozwiązanie wzorcowe: Kompresja powtórzeń."""


def skompresuj(tekst):
    # Przejście po seriach; kawałki zbieramy w liście i łączymy raz przez join.
    # Czas O(n), pamięć O(n).
    kawalki = []
    i = 0
    while i < len(tekst):
        j = i
        while j < len(tekst) and tekst[j] == tekst[i]:
            j += 1
        kawalki.append(tekst[i])
        if j - i > 1:
            kawalki.append(str(j - i))
        i = j
    return "".join(kawalki)
