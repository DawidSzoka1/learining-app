"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_slowo_na_planszy():
    plansza = ["KOTA",
               "RAKI",
               "LOSY"]
    assert slowo_na_planszy(plansza, "KRAK") is True
    assert slowo_na_planszy(plansza, "TKS") is True
    assert slowo_na_planszy(plansza, "KOK") is False
    assert slowo_na_planszy(plansza, "TAKS") is False
    assert slowo_na_planszy(plansza, "KOTA") is True
    assert slowo_na_planszy(plansza, "YSOLRKOTAIKA") is True
    assert slowo_na_planszy(plansza, "") is True
    assert slowo_na_planszy([], "A") is False
    assert slowo_na_planszy(["A"], "A") is True
    assert slowo_na_planszy(["A"], "AA") is False
    assert slowo_na_planszy(["ABA", "BAB"], "ABABAB") is True
