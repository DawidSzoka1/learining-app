"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_adresy_ip():
    assert sorted(adresy_ip("25525511135")) == ["255.255.11.135", "255.255.111.35"]
    assert adresy_ip("0000") == ["0.0.0.0"]
    assert sorted(adresy_ip("101023")) == ["1.0.10.23", "1.0.102.3", "10.1.0.23", "10.10.2.3", "101.0.2.3"]
    assert adresy_ip("123") == []
    assert adresy_ip("") == []
    assert adresy_ip("1234567890123") == []
    assert adresy_ip("256256256256") == []
    assert adresy_ip("10001") == ["10.0.0.1"]
    assert sorted(adresy_ip("010010")) == ["0.10.0.10", "0.100.1.0"]
