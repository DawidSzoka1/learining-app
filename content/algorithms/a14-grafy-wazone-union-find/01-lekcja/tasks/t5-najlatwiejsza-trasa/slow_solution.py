"""Wolne rozwiązanie: ta sama idea bez kopca. Pole o najmniejszym wysiłku jest szukane pętlą po siatce, O(P^2)."""


def min_wysilek(wysokosci):
    w, k = len(wysokosci), len(wysokosci[0])
    niesk = float("inf")
    wysilek = [[niesk] * k for _ in range(w)]
    wysilek[0][0] = 0
    gotowe = [[False] * k for _ in range(w)]
    while True:
        najlepszy, r, c = niesk, -1, -1
        for i in range(w):
            wiersz, gotowy = wysilek[i], gotowe[i]
            for j in range(k):
                if not gotowy[j] and wiersz[j] < najlepszy:
                    najlepszy, r, c = wiersz[j], i, j
        if r == w - 1 and c == k - 1:
            return najlepszy
        gotowe[r][c] = True
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < w and 0 <= nc < k:
                nowy = max(najlepszy, abs(wysokosci[nr][nc] - wysokosci[r][c]))
                if nowy < wysilek[nr][nc]:
                    wysilek[nr][nc] = nowy
