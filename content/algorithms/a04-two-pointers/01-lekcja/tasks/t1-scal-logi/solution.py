"""Rozwiązanie wzorcowe: Dwa posortowane logi."""


def scal_logi(a, b):
    # Dwa indeksy, po jednym na listę; zawsze bierzemy mniejszy z bieżących elementów.
    # Czas O(n + m), pamięć O(n + m) na wynik.
    wynik = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            wynik.append(a[i])
            i += 1
        else:
            wynik.append(b[j])
            j += 1
    wynik.extend(a[i:])
    wynik.extend(b[j:])
    return wynik
