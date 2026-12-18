"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_uprosc_sciezke():
    assert uprosc_sciezke("/api/v1/../users/./42/") == "/api/users/42"
    assert uprosc_sciezke("//a///b") == "/a/b"
    assert uprosc_sciezke("/../") == "/"
    assert uprosc_sciezke("/a/...//b.txt") == "/a/.../b.txt"
    assert uprosc_sciezke("/") == "/"
    assert uprosc_sciezke("/a/b/c/../../..") == "/"
    assert uprosc_sciezke("/a/./b/../../c/") == "/c"
