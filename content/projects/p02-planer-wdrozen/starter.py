"""Planer wdrożeń z zależnościami. Treść: TRESC.md. Testy: learn task test p02-planer-wdrozen.

Usługi mają numery 0..n-1. Para (a, b) w `zaleznosci` znaczy: wdrożenie a musi się skończyć, zanim ruszy b.
"""


def kolejnosc(n, zaleznosci):
    """Zwróć leksykograficznie najmniejszą poprawną kolejność wdrożeń albo None, gdy jest cykl."""
    raise NotImplementedError


def czas_minimalny(n, czasy, zaleznosci):
    """Zwróć czas zakończenia wszystkich wdrożeń przy nieograniczonej liczbie workerów albo None przy cyklu."""
    raise NotImplementedError


def harmonogram(n, czasy, zaleznosci, workery):
    """Zwróć listę czasów startu usług według reguły z treści albo None, gdy jest cykl."""
    raise NotImplementedError


def znajdz_cykl(n, zaleznosci):
    """Zwróć listę usług tworzących cykl zależności albo None, gdy cyklu nie ma."""
    raise NotImplementedError
