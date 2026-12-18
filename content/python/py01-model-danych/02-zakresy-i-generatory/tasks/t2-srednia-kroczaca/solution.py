"""Idea: domknięcie trzyma kolejkę ostatnich n pomiarów i ich bieżącą sumę. Nowy pomiar dodajemy do sumy,
a gdy kolejka jest pełna, odejmujemy ten, który z niej wypada. Dzięki temu nie sumujemy okna od nowa.
Czas: O(1) na wywołanie dodaj, pamięć: O(n)."""

from collections import deque


def stworz_srednia_kroczaca(n):
    if n < 1:
        raise ValueError("n musi być dodatnie")
    okno = deque()
    suma = 0

    def dodaj(x):
        nonlocal suma
        okno.append(x)
        suma += x
        if len(okno) > n:
            suma -= okno.popleft()
        return suma / len(okno)

    return dodaj
