"""Rozwiązanie wzorcowe: Fragmenty o zadanej sumie."""


def fragmenty_o_sumie(liczby, cel):
    # Sumy prefiksowe w słowniku: suma -> ile razy wystąpiła. Fragment kończący się tutaj ma sumę
    # cel, gdy wcześniej była suma prefiksowa równa (obecna - cel).
    # Czas O(n), pamięć O(n).
    ile_prefiksow = {0: 1}
    suma = 0
    wynik = 0
    for x in liczby:
        suma += x
        wynik += ile_prefiksow.get(suma - cel, 0)
        ile_prefiksow[suma] = ile_prefiksow.get(suma, 0) + 1
    return wynik
