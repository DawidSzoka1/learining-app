"""Rozwiązanie wzorcowe: Co zmieścić w oknie serwisowym."""


def max_wartosc(czasy, wartosci, pojemnosc):
    # dp[c] = najlepsza wartość przy łącznym czasie najwyżej c, z dotychczas rozpatrzonych zmian.
    # Dla każdej zmiany idę po c OD KOŃCA: wtedy dp[c - czas] pochodzi jeszcze sprzed tej zmiany,
    # więc żadna zmiana nie zostanie wzięta dwa razy. Czas O(n · pojemnosc), pamięć O(pojemnosc).
    dp = [0] * (pojemnosc + 1)
    for czas, wartosc in zip(czasy, wartosci):
        for c in range(pojemnosc, czas - 1, -1):
            kandydat = dp[c - czas] + wartosc
            if kandydat > dp[c]:
                dp[c] = kandydat
    return dp[pojemnosc]
