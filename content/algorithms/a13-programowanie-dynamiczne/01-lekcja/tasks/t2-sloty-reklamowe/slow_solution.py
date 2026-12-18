"""Wolne rozwiązanie: rekurencja „weź albo pomiń” bez zapamiętywania. Poprawne, ale wykładnicze."""


def najlepszy_zysk(zyski):
    def od(i):
        if i >= len(zyski):
            return 0
        return max(od(i + 1), zyski[i] + od(i + 2))

    return od(0)
