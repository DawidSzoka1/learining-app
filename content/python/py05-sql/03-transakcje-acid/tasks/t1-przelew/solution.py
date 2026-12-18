"""Idea: jedna transakcja w `with db:` (commit na końcu, rollback przy każdym wyjątku). Odjęcie to atomowy UPDATE
z warunkiem `saldo >= kwota`, więc odczyt i zapis salda dzieją się w bazie w jednej instrukcji i równoległe
przelewy nie gubią zmian. rowcount = 0 oznacza brak konta albo brak środków; rozróżniamy to jednym SELECT
(czy oba konta istnieją) w tej samej transakcji (po UPDATE mamy już blokadę zapisu, więc nikt nie zmieni danych pod nami).
Czas: O(1) zapytań, pamięć: O(1)."""
import sqlite3


class BrakSrodkow(Exception):
    """Na koncie źródłowym jest za mało pieniędzy."""


def przelej(db, z_konta, na_konto, kwota):
    if kwota <= 0:
        raise ValueError("kwota musi być dodatnia")
    if z_konta == na_konto:
        raise ValueError("to samo konto")
    with db:
        kur = db.execute(
            "UPDATE konta SET saldo = saldo - ? WHERE id = ? AND saldo >= ?", (kwota, z_konta, kwota)
        )
        if kur.rowcount == 0:
            (ile,) = db.execute("SELECT COUNT(*) FROM konta WHERE id IN (?, ?)", (z_konta, na_konto)).fetchone()
            if ile < 2:
                raise LookupError("brak konta")
            raise BrakSrodkow(f"za mało środków na koncie {z_konta}")
        kur = db.execute("UPDATE konta SET saldo = saldo + ? WHERE id = ?", (kwota, na_konto))
        if kur.rowcount == 0:
            raise LookupError(f"brak konta {na_konto}")
        db.execute("INSERT INTO historia (z_konta, na_konto, kwota) VALUES (?, ?, ?)", (z_konta, na_konto, kwota))
