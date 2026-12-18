"""Rozwiązanie wzorcowe: Najkrótszy fragment o wystarczającej sumie."""



def najkrotszy_fragment(liczby, prog):
    # Zmienne okno: rozszerzaj w prawo; dopóki suma >= prog, zapisz długość i zwężaj z lewej.
    # Działa, bo liczby są dodatnie. Czas O(n), pamięć O(1).
    lewo = 0
    suma = 0
    najlepsza = float("inf")
    for prawo, x in enumerate(liczby):
        suma += x
        while suma >= prog:
            najlepsza = min(najlepsza, prawo - lewo + 1)
            suma -= liczby[lewo]
            lewo += 1
    return 0 if najlepsza == float("inf") else najlepsza
