"""Idea: pula wątków o rozmiarze max_rownolegle sama pilnuje limitu, bo więcej wątków roboczych nie istnieje.
Każdy adres zgłaszamy przez submit i zapamiętujemy Future. Potem przechodzimy po adresach w kolejności wejścia:
result() zwraca wynik albo rzuca wyjątek z wątku, który łapiemy i odkładamy do `bledy`.
Czas: ok. ceil(n / max_rownolegle) * czas jednego pobrania, pamięć: O(n)."""
from concurrent.futures import ThreadPoolExecutor


def pobierz_wszystkie(adresy, pobierz, max_rownolegle=8):
    if max_rownolegle < 1:
        raise ValueError("max_rownolegle musi być >= 1")
    wyniki, bledy = {}, {}
    if not adresy:
        return wyniki, bledy
    with ThreadPoolExecutor(max_workers=max_rownolegle) as ex:
        przyszle = [(adres, ex.submit(pobierz, adres)) for adres in adresy]
        for adres, przyszly in przyszle:
            try:
                wyniki[adres] = przyszly.result()
            except Exception as e:  # noqa: BLE001
                bledy[adres] = e
    return wyniki, bledy
