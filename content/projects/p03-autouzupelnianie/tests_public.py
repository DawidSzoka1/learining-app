"""Testy publiczne (przykłady z treści)."""

from rozwiazanie import *  # noqa: F403


def test_przyklad():
    a = Autouzupelnianie()
    a.dodaj("python", 5)
    a.dodaj("pytest", 3)
    a.dodaj("pandas", 3)
    a.dodaj("pip")
    assert a.podpowiedzi("p") == ["python", "pandas", "pytest"]
    assert a.podpowiedzi("py") == ["python", "pytest"]
    assert a.podpowiedzi("pi") == ["pip"]
    assert a.podpowiedzi("java") == []
    a.dodaj("pip", 4)
    assert a.podpowiedzi("p") == ["pip", "python", "pandas"]
    a.usun("python")
    assert a.podpowiedzi("py") == ["pytest"]
    assert a.podpowiedzi("") == ["pip", "pandas", "pytest"]
    a.usun("nie ma takiej")
    a.dodaj("python")
    assert a.podpowiedzi("pyt") == ["pytest", "python"]


def test_spacje_i_cala_fraza():
    a = Autouzupelnianie()
    a.dodaj("python list", 2)
    a.dodaj("python", 2)
    a.dodaj("python dict", 2)
    assert a.podpowiedzi("python") == ["python", "python dict", "python list"]
    assert a.podpowiedzi("python ") == ["python dict", "python list"]
