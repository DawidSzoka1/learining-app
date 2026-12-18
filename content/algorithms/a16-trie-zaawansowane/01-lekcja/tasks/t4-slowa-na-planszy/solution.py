"""Rozwiązanie wzorcowe: Wszystkie słowa na planszy."""


def znajdz_slowa(plansza, slowa):
    # Drzewo prefiksowe wszystkich słów i jeden backtracking z każdego pola. Schodzę po planszy i po
    # drzewie jednocześnie: jeśli litera pola nie jest dzieckiem bieżącego węzła, żadne słowo nie zaczyna
    # się od tej ścieżki i wracam od razu. Znalezione słowo usuwam z węzła, a puste gałęzie odcinam,
    # żeby nie szukać ich drugi raz. Czas w najgorszym razie O(P · 4 · 3^(D-1)), gdzie P to liczba pól,
    # a D długość najdłuższego słowa, ale w praktyce drzewo ucina większość ścieżek. Pamięć O(suma długości).
    korzen = {}
    for s in slowa:
        w = korzen
        for z in s:
            w = w.setdefault(z, {})
        w["$"] = s
    wiersze, kolumny = len(plansza), len(plansza[0])
    znalezione = []

    def idz(r, c, rodzic):
        z = plansza[r][c]
        wezel = rodzic[z]
        if "$" in wezel:
            znalezione.append(wezel.pop("$"))
        plansza[r][c] = "#"  # pole zajęte w bieżącej ścieżce
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < wiersze and 0 <= nc < kolumny and plansza[nr][nc] in wezel:
                idz(nr, nc, wezel)
        plansza[r][c] = z  # cofnij
        if not wezel:
            del rodzic[z]  # gałąź bez słów: nikt już jej nie potrzebuje

    for r in range(wiersze):
        for c in range(kolumny):
            if plansza[r][c] in korzen:
                idz(r, c, korzen)
    return sorted(znalezione)
