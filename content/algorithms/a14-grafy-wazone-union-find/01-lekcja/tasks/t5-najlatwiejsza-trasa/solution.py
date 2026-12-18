"""Rozwiązanie wzorcowe: Najłatwiejsza trasa przez góry."""


import heapq


def min_wysilek(wysokosci):
    # Dijkstra, w którym „długość” drogi to największy krok na niej, a nie suma: nowa wartość dla sąsiada
    # to max(dotychczasowy wysiłek, różnica wysokości). Zachłanny wybór pola o najmniejszym wysiłku
    # dalej jest poprawny, bo wysiłek wzdłuż trasy nigdy nie maleje.
    # Czas O(P log P), pamięć O(P), gdzie P to liczba pól.
    w, k = len(wysokosci), len(wysokosci[0])
    niesk = float("inf")
    wysilek = [[niesk] * k for _ in range(w)]
    wysilek[0][0] = 0
    kopiec = [(0, 0, 0)]
    while kopiec:
        e, r, c = heapq.heappop(kopiec)
        if r == w - 1 and c == k - 1:
            return e
        if e > wysilek[r][c]:
            continue
        h = wysokosci[r][c]
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < w and 0 <= nc < k:
                nowy = max(e, abs(wysokosci[nr][nc] - h))
                if nowy < wysilek[nr][nc]:
                    wysilek[nr][nc] = nowy
                    heapq.heappush(kopiec, (nowy, nr, nc))
    return 0
