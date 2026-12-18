"""Testy ukryte: losowe przelewy porównane z modelem, wycofanie przy błędzie w połowie, przelewy z wielu wątków."""
import random
import sqlite3
import sys
import threading

import pytest

from pomocnicze import historia, nowy_bank, odtworz, stan
from rozwiazanie import BrakSrodkow, przelej


def test_losowo_jak_model(tmp_path):
    rng = random.Random(5054)
    salda = {i: rng.randint(0, 500) for i in range(1, 6)}
    db = nowy_bank(tmp_path / "bank.db", salda)
    model, wpisy = dict(salda), []
    for _ in range(400):
        z, na = rng.randint(0, 6), rng.randint(0, 6)
        kwota = rng.choice([-5, 0, 1, 50, 120, 300])
        if kwota <= 0 or z == na:
            oczekiwany = ValueError
        elif z not in model or na not in model:
            oczekiwany = LookupError
        elif model[z] < kwota:
            oczekiwany = BrakSrodkow
        else:
            oczekiwany = None
        if oczekiwany is None:
            przelej(db, z, na, kwota)
            model[z] -= kwota
            model[na] += kwota
            wpisy.append((z, na, kwota))
        else:
            with pytest.raises(oczekiwany):
                przelej(db, z, na, kwota)
        assert not db.in_transaction, "po każdym wywołaniu transakcja ma być zakończona"
    assert stan(db) == model
    assert historia(db) == wpisy


def test_brakujace_konto_docelowe_nie_zmienia_zrodla(tmp_path):
    db = nowy_bank(tmp_path / "bank.db", {1: 500})
    with pytest.raises(LookupError):
        przelej(db, 1, 2, 100)
    assert stan(db) == {1: 500}
    with pytest.raises(LookupError):
        przelej(db, 7, 1, 100)
    assert stan(db) == {1: 500}
    assert historia(db) == []


def test_blad_przy_historii_wycofuje_wszystko(tmp_path):
    db = nowy_bank(tmp_path / "bank.db", {1: 1000, 2: 0, 3: 0})
    db.execute(
        "CREATE TRIGGER blokada BEFORE INSERT ON historia WHEN NEW.na_konto = 3 "
        "BEGIN SELECT RAISE(ABORT, 'konto 3 zablokowane'); END"
    )
    db.commit()
    with pytest.raises(sqlite3.DatabaseError):
        przelej(db, 1, 3, 100)
    assert not db.in_transaction
    inne = sqlite3.connect(tmp_path / "bank.db")
    assert stan(inne) == {1: 1000, 2: 0, 3: 0}, "odjęcie i dodanie mają zostać wycofane"
    przelej(db, 1, 2, 100)
    assert stan(inne) == {1: 900, 2: 100, 3: 0}, "po błędzie kolejne przelewy działają"


def test_zmiany_widoczne_dla_innego_polaczenia(tmp_path):
    db = nowy_bank(tmp_path / "bank.db", {1: 50, 2: 50})
    przelej(db, 1, 2, 50)
    inne = sqlite3.connect(tmp_path / "bank.db")
    assert stan(inne) == {1: 0, 2: 100}
    assert historia(inne) == [(1, 2, 50)]


@pytest.mark.parametrize("seed", [1, 2])
def test_rownolegle_przelewy(tmp_path, seed):
    sciezka = tmp_path / "bank.db"
    salda = {i: 300 for i in range(1, 5)}
    nowy_bank(sciezka, salda).close()
    bledy = []
    stary = sys.getswitchinterval()
    sys.setswitchinterval(1e-5)

    def pracownik(nr):
        rng = random.Random(seed * 100 + nr)
        db = sqlite3.connect(sciezka, timeout=30)
        try:
            for _ in range(150):
                z, na = rng.sample(sorted(salda), 2)
                try:
                    przelej(db, z, na, rng.choice([10, 40, 90, 200]))
                except BrakSrodkow:
                    pass
        except Exception as e:  # noqa: BLE001
            bledy.append(e)
        finally:
            db.close()

    try:
        watki = [threading.Thread(target=pracownik, args=(i,)) for i in range(4)]
        for w in watki:
            w.start()
        for w in watki:
            w.join(timeout=120)
    finally:
        sys.setswitchinterval(stary)
    assert not bledy, bledy[:3]
    db = sqlite3.connect(sciezka)
    koncowe = stan(db)
    assert sum(koncowe.values()) == sum(salda.values())
    assert min(koncowe.values()) >= 0
    assert koncowe == odtworz(salda, historia(db)), "saldo nie zgadza się z historią: utracona aktualizacja"
