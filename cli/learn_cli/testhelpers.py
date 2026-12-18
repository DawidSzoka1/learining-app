"""Pomocnicze funkcje do testów zadań (kopiowane obok testów przy uruchamianiu)."""

from __future__ import annotations

import time
from typing import Callable, TypeVar

T = TypeVar("T")


def w_czasie(fn: Callable[[], T], limit_s: float, opis: str = "") -> T:
    """Uruchamia fn i sprawdza, że zmieściła się w limicie.

    Limity są dobrane z dużym zapasem: rozwiązanie o wymaganej złożoności mieści się w nich kilkukrotnie
    nawet na wolnym laptopie, a rozwiązanie o gorszej złożoności przekracza je wielokrotnie.
    """
    start = time.perf_counter()
    wynik = fn()
    czas = time.perf_counter() - start
    assert czas <= limit_s, (
        f"za wolno{': ' + opis if opis else ''}: {czas:.2f} s przy limicie {limit_s} s. "
        "Sprawdź złożoność czasową z treści zadania."
    )
    return wynik


def szczyt_pamieci(fn: Callable[[], T]) -> tuple[T, int]:
    """Zwraca (wynik, szczyt dodatkowej pamięci w bajtach) zmierzony przez tracemalloc.

    Służy do sprawdzania wymagania „O(1) dodatkowej pamięci”: kopia listy o n elementach to ok. 8·n bajtów,
    a kilka zmiennych to najwyżej kilkaset bajtów.
    """
    import tracemalloc

    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        start, _ = tracemalloc.get_traced_memory()
        wynik = fn()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return wynik, peak - start


def bez_wywolan(modul, *zakazane: str) -> None:
    """Sprawdza, że w kodzie rozwiązania nie ma zakazanych wywołań (np. sorted przy zadaniu „bez sortowania”)."""
    import ast
    import inspect

    drzewo = ast.parse(inspect.getsource(modul))
    for wezel in ast.walk(drzewo):
        if isinstance(wezel, ast.Call):
            f = wezel.func
            nazwa = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            assert nazwa not in zakazane, f"w tym zadaniu nie wolno używać {nazwa}()"
