"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_slownik_prefiksow():
    s = SlownikPrefiksow()
    assert s.ile_z_prefiksem("") == 0
    assert s.zawiera("") is False
    s.dodaj("kot")
    s.dodaj("kotlet")
    s.dodaj("koza")
    s.dodaj("kot")
    assert s.zawiera("kot") is True
    assert s.zawiera("ko") is False
    assert s.zawiera("kotlety") is False
    assert s.ile_z_prefiksem("ko") == 3
    assert s.ile_z_prefiksem("kot") == 2
    assert s.ile_z_prefiksem("kotlet") == 1
    assert s.ile_z_prefiksem("pies") == 0
    assert s.ile_z_prefiksem("") == 3
