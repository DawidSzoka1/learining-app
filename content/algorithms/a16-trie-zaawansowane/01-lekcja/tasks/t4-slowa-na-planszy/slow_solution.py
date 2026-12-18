"""Wolne rozwiązanie: osobny backtracking po całej planszy dla każdego słowa."""


def znajdz_slowa(plansza, slowa):
    wiersze, kolumny = len(plansza), len(plansza[0])

    def jest(slowo):
        uzyte = set()

        def idz(r, c, i):
            if plansza[r][c] != slowo[i]:
                return False
            if i == len(slowo) - 1:
                return True
            uzyte.add((r, c))
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < wiersze and 0 <= nc < kolumny and (nr, nc) not in uzyte and idz(nr, nc, i + 1):
                    uzyte.discard((r, c))
                    return True
            uzyte.discard((r, c))
            return False

        return any(idz(r, c, 0) for r in range(wiersze) for c in range(kolumny))

    return sorted({s for s in slowa if s and jest(s)})
