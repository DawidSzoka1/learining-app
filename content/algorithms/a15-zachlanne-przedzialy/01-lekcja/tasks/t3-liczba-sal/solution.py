"""Rozwiązanie wzorcowe: Ile sal potrzeba."""
import heapq


def ile_sal(spotkania):
    # Spotkania po kolei według początku. Kopiec trzyma końce spotkań, które zajmują teraz sale.
    # Jeśli najwcześniej zwalniana sala jest wolna w chwili początku (koniec <= poczatek), biorę ją,
    # w przeciwnym razie otwieram nową. Liczba sal to największy rozmiar kopca, a ponieważ kopiec nigdy
    # nie maleje, jest to jego rozmiar na końcu. Czas O(n log n), pamięć O(n).
    zajete = []
    for poczatek, koniec in sorted(spotkania):
        if zajete and zajete[0] <= poczatek:
            heapq.heapreplace(zajete, koniec)
        else:
            heapq.heappush(zajete, koniec)
    return len(zajete)
