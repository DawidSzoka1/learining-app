"""Analizator logów serwera. Treść: TRESC.md. Testy: learn task test p01-analizator-logow.

Wpis logu to krotka (czas, endpoint, status, ms); lista `logi` jest posortowana rosnąco po czasie.
"""


def top_endpointy(logi, k):
    """Zwróć listę k par (endpoint, liczba_żądań): najwięcej żądań pierwsze, remis alfabetycznie."""
    raise NotImplementedError


def szczyt_ruchu(logi, w):
    """Zwróć (liczba, start): najwięcej żądań w oknie [start, start + w - 1] i najwcześniejszy taki start."""
    raise NotImplementedError


def percentyle(logi, p):
    """Zwróć słownik endpoint -> p-ty percentyl czasu odpowiedzi (metoda najbliższej rangi)."""
    raise NotImplementedError


def bledy_w_przedzialach(logi, zapytania):
    """Dla każdej pary (od, do) zwróć liczbę wpisów ze statusem >= 500 i czasem w [od, do]."""
    raise NotImplementedError
