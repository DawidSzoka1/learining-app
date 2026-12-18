"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def _poprawna_kolejnosc(zaleznosci, wynik):
    if sorted(wynik) != sorted(zaleznosci):
        return False
    pozycja = {usluga: i for i, usluga in enumerate(wynik)}
    return all((pozycja[wczesniej] < pozycja[usluga] for usluga, lista in zaleznosci.items() for wczesniej in lista))


def test_kolejnosc_wdrozenia():
    zaleznosci = {"api": ["db", "cache"], "db": [], "cache": ["db"], "web": ["api"]}
    assert kolejnosc_wdrozenia(zaleznosci) == ["db", "cache", "api", "web"]
    zaleznosci = {"a": [], "b": []}
    assert _poprawna_kolejnosc(zaleznosci, kolejnosc_wdrozenia(zaleznosci))
    assert kolejnosc_wdrozenia({"a": ["b"], "b": ["a"]}) == []
    assert kolejnosc_wdrozenia({}) == []
    assert kolejnosc_wdrozenia({"sam": []}) == ["sam"]
    assert kolejnosc_wdrozenia({"a": ["a"]}) == []
    assert kolejnosc_wdrozenia({"x": [], "a": ["b"], "b": ["c"], "c": ["a"]}) == []
    zaleznosci = {"web": ["api", "auth"], "api": ["db", "auth", "kolejka"], "auth": ["db"], "db": [],
                  "kolejka": [], "worker": ["kolejka", "db"], "metryki": []}
    assert _poprawna_kolejnosc(zaleznosci, kolejnosc_wdrozenia(zaleznosci))
