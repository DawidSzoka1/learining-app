"""Rozwiązanie wzorcowe: Najbardziej obciążone minuty."""



def najlepsze_okno(liczby_zadan, k):
    # Stałe okno: suma pierwszych k, potem przy każdym kroku + nowy element - element, który wypada.
    # Czas O(n), pamięć O(1).
    if len(liczby_zadan) < k:
        return None
    suma = sum(liczby_zadan[i] for i in range(k))  # bez wycinka: pamięć O(1)
    najlepsza = suma
    for prawo in range(k, len(liczby_zadan)):
        suma += liczby_zadan[prawo] - liczby_zadan[prawo - k]
        najlepsza = max(najlepsza, suma)
    return najlepsza
