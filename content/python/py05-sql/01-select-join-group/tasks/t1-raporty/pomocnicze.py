"""Budowanie losowej bazy sklepu i liczenie oczekiwanych wyników w czystym Pythonie (dla testów)."""
import random
import sqlite3

SCHEMAT = """
CREATE TABLE klienci   (id INTEGER PRIMARY KEY, imie TEXT NOT NULL, miasto TEXT);
CREATE TABLE produkty  (id INTEGER PRIMARY KEY, nazwa TEXT NOT NULL, kategoria TEXT NOT NULL, cena INTEGER NOT NULL);
CREATE TABLE zamowienia(id INTEGER PRIMARY KEY, klient_id INTEGER NOT NULL REFERENCES klienci(id), data TEXT NOT NULL);
CREATE TABLE pozycje   (zamowienie_id INTEGER NOT NULL REFERENCES zamowienia(id),
                        produkt_id INTEGER NOT NULL REFERENCES produkty(id), ilosc INTEGER NOT NULL);
"""


def zbuduj(dane):
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMAT)
    db.executemany("INSERT INTO klienci VALUES (?, ?, ?)", dane["klienci"])
    db.executemany("INSERT INTO produkty VALUES (?, ?, ?, ?)", dane["produkty"])
    db.executemany("INSERT INTO zamowienia VALUES (?, ?, ?)", dane["zamowienia"])
    db.executemany("INSERT INTO pozycje VALUES (?, ?, ?)", dane["pozycje"])
    db.commit()
    return db


def losowe_dane(rng, n_klientow=None):
    n_k = n_klientow if n_klientow is not None else rng.randint(0, 12)
    miasta = ["Gdansk", "Krakow", "Poznan", None]
    klienci = [(i, f"K{i}", rng.choice(miasta)) for i in rng.sample(range(1, 100), n_k)]
    kategorie = ["ksiazki", "gry", "rtv", "agd"]
    produkty = [(i, f"P{i}", rng.choice(kategorie), rng.choice([100, 250, 999, 1500, 5000])) for i in range(1, rng.randint(2, 9))]
    zamowienia, pozycje = [], []
    zid = 1
    for kid, _, _ in klienci:
        for _ in range(rng.choice([0, 0, 1, 2, 3])):
            data = f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
            zamowienia.append((zid, kid, data))
            for _ in range(rng.choice([0, 1, 1, 2, 3])):
                pozycje.append((zid, rng.choice(produkty)[0], rng.randint(1, 4)))
            zid += 1
    return {"klienci": klienci, "produkty": produkty, "zamowienia": zamowienia, "pozycje": pozycje}


def wartosci_zamowien(d):
    cena = {p[0]: p[3] for p in d["produkty"]}
    wartosc = {z[0]: 0 for z in d["zamowienia"]}
    for zid, pid, ilosc in d["pozycje"]:
        wartosc[zid] += ilosc * cena[pid]
    return wartosc


def oczekiwany_przychod(d):
    produkt = {p[0]: p for p in d["produkty"]}
    suma = {}
    for _, pid, ilosc in d["pozycje"]:
        kat = produkt[pid][2]
        suma[kat] = suma.get(kat, 0) + ilosc * produkt[pid][3]
    return sorted(suma.items(), key=lambda kv: (-kv[1], kv[0]))


def oczekiwani_bez_zamowien(d):
    z = {zam[1] for zam in d["zamowienia"]}
    return sorted(k[0] for k in d["klienci"] if k[0] not in z)


def oczekiwana_srednia(d, od, do):
    w = wartosci_zamowien(d)
    wybrane = [w[z[0]] for z in d["zamowienia"] if od <= z[2] <= do]
    return round(sum(wybrane) / len(wybrane), 2) if wybrane else None


def oczekiwany_najlepszy(d):
    w = wartosci_zamowien(d)
    wydatki = {}
    for zid, kid, _ in d["zamowienia"]:
        wydatki[kid] = wydatki.get(kid, 0) + w[zid]
    wynik = {}
    for kid, _, miasto in sorted(d["klienci"]):
        s = wydatki.get(kid, 0)
        if miasto is None or s == 0:
            continue
        if miasto not in wynik or s > wynik[miasto][1]:
            wynik[miasto] = (kid, s)
    return wynik
