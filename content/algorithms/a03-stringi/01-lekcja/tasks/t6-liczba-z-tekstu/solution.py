"""Rozwiązanie wzorcowe: Liczba z nagłówka."""


def liczba_z_tekstu(tekst):
    # Ręczny parser: spacje, znak, cyfry. Cyfra to ord(znak) - ord("0"), liczba rośnie jako liczba * 10 + cyfra.
    # Czas O(n), pamięć O(1).
    i = 0
    while i < len(tekst) and tekst[i] == " ":
        i += 1
    znak = 1
    if i < len(tekst) and tekst[i] in "+-":
        if tekst[i] == "-":
            znak = -1
        i += 1
    liczba = 0
    cyfr = 0
    while i < len(tekst) and "0" <= tekst[i] <= "9":
        liczba = liczba * 10 + (ord(tekst[i]) - ord("0"))
        cyfr += 1
        i += 1
    if cyfr == 0:
        return None
    return znak * liczba
