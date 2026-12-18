"""Idea: kolejka o stałej długości n (deque z maxlen). Każdy nowy element wypycha najstarszy.
Gdy kolejka jest pełna, oddajemy jej zawartość jako krotkę.
Czas: O(n) na okno (budowa krotki), pamięć: O(n) niezależnie od długości wejścia."""

from collections import deque


def okna(iterowalny, n):
    if n < 1:
        raise ValueError("n musi być dodatnie")
    okno = deque(maxlen=n)
    for element in iterowalny:
        okno.append(element)
        if len(okno) == n:
            yield tuple(okno)
