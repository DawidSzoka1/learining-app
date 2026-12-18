"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_wspolny_poczatek():
    assert wspolny_poczatek(["/api/v1/users", "/api/v1/orders", "/api/v2/users"]) == "/api/v"
    assert wspolny_poczatek(["logs/app", "data/app"]) == ""
    assert wspolny_poczatek(["/health"]) == "/health"
    assert wspolny_poczatek([]) == ""
    assert wspolny_poczatek(["/api", ""]) == ""
    assert wspolny_poczatek(["/api/users", "/api"]) == "/api"
    assert wspolny_poczatek(["abc", "abc"]) == "abc"
