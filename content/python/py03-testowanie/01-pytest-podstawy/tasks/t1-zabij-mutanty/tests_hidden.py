"""Testy ukryte: kilka poprawnych implementacji (muszą przejść) i komplet mutantów (każdy musi być odrzucony)."""
import statistics

import pytest

from rozwiazanie import sprawdz


# ---------------------------------------------------------------- poprawne


def poprawna_klasyczna(liczby):
    if not liczby:
        raise ValueError("pusta lista")
    p = sorted(liczby)
    n = len(p)
    return p[n // 2] if n % 2 else (p[n // 2 - 1] + p[n // 2]) / 2


def poprawna_statistics(liczby):
    if len(liczby) == 0:
        raise ValueError
    return statistics.median(liczby)


def poprawna_zawsze_float(liczby):
    return float(poprawna_klasyczna(liczby))


def poprawna_na_kopii(liczby):
    kopia = list(liczby)
    if not kopia:
        raise ValueError("mediana pustej listy nie istnieje")
    kopia.sort()
    srodek = len(kopia) // 2
    if len(kopia) % 2:
        return kopia[srodek]
    return sum(kopia[srodek - 1 : srodek + 1]) / 2


@pytest.mark.parametrize(
    "impl", [poprawna_klasyczna, poprawna_statistics, poprawna_zawsze_float, poprawna_na_kopii]
)
def test_poprawne_przechodza(impl):
    sprawdz(impl)


# ---------------------------------------------------------------- mutanty


def m_bez_sortowania(liczby):
    if not liczby:
        raise ValueError
    n = len(liczby)
    return liczby[n // 2] if n % 2 else (liczby[n // 2 - 1] + liczby[n // 2]) / 2


def m_parzysta_dolny(liczby):
    if not liczby:
        raise ValueError
    p = sorted(liczby)
    return p[(len(p) - 1) // 2]


def m_parzysta_gorny(liczby):
    if not liczby:
        raise ValueError
    p = sorted(liczby)
    return p[len(p) // 2]


def m_dzielenie_calkowite(liczby):
    if not liczby:
        raise ValueError
    p = sorted(liczby)
    n = len(p)
    return p[n // 2] if n % 2 else (p[n // 2 - 1] + p[n // 2]) // 2


def m_sortuje_w_miejscu(liczby):
    if not liczby:
        raise ValueError
    liczby.sort()
    n = len(liczby)
    return liczby[n // 2] if n % 2 else (liczby[n // 2 - 1] + liczby[n // 2]) / 2


def m_pusta_none(liczby):
    if not liczby:
        return None
    return poprawna_klasyczna(liczby)


def m_pusta_zero(liczby):
    if not liczby:
        return 0
    return poprawna_klasyczna(liczby)


def m_pusta_index_error(liczby):
    p = sorted(liczby)
    n = len(p)
    return p[n // 2] if n % 2 else (p[n // 2 - 1] + p[n // 2]) / 2 if n else p[0]


def m_usuwa_duplikaty(liczby):
    return poprawna_klasyczna(sorted(set(liczby)))


def m_sortuje_po_module(liczby):
    if not liczby:
        raise ValueError
    p = sorted(liczby, key=abs)
    n = len(p)
    return p[n // 2] if n % 2 else (p[n // 2 - 1] + p[n // 2]) / 2


def m_jeden_element_blad(liczby):
    if len(liczby) < 2:
        raise ValueError
    return poprawna_klasyczna(liczby)


def m_srednia_zamiast_mediany(liczby):
    if not liczby:
        raise ValueError
    return sum(liczby) / len(liczby)


def m_sortuje_malejaco_i_dolny(liczby):
    if not liczby:
        raise ValueError
    p = sorted(liczby, reverse=True)
    n = len(p)
    return p[n // 2] if n % 2 else p[n // 2]


def m_zaokragla(liczby):
    return round(poprawna_klasyczna(liczby))


MUTANTY = [
    m_bez_sortowania,
    m_parzysta_dolny,
    m_parzysta_gorny,
    m_dzielenie_calkowite,
    m_sortuje_w_miejscu,
    m_pusta_none,
    m_pusta_zero,
    m_pusta_index_error,
    m_usuwa_duplikaty,
    m_sortuje_po_module,
    m_jeden_element_blad,
    m_srednia_zamiast_mediany,
    m_sortuje_malejaco_i_dolny,
    m_zaokragla,
]


@pytest.mark.parametrize("mutant", MUTANTY, ids=lambda f: f.__name__)
def test_mutant_odrzucony(mutant):
    with pytest.raises(BaseException):  # pytest.fail i pytest.raises zgłaszają wyjątek spoza Exception
        sprawdz(mutant)


def test_sprawdz_nic_nie_zwraca():
    assert sprawdz(poprawna_klasyczna) is None
