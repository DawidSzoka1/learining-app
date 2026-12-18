---
id: py05-sql.l03
title: "Transakcje, ACID i poziomy izolacji"
estimated_minutes: 45
objectives:
  - "Wyjaśniam ACID na przykładzie przelewu i wiem, co gwarantuje każda litera"
  - "Poprawnie zatwierdzam i wycofuję transakcje w sqlite3 (commit, rollback, `with db:`)"
  - "Nazywam anomalie współbieżności i dopasowuję je do poziomów izolacji, z domyślnymi poziomami PostgreSQL i MySQL"
  - "Zapobiegam utraconej aktualizacji: atomowy UPDATE, SELECT FOR UPDATE, blokowanie optymistyczne"
sources:
  - title: "PostgreSQL: Transaction Isolation"
    url: "https://www.postgresql.org/docs/current/transaction-iso.html"
    kind: docs
  - title: "MySQL 8.4: Transaction Isolation Levels (InnoDB)"
    url: "https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html"
    kind: docs
  - title: "SQLite: Isolation In SQLite"
    url: "https://www.sqlite.org/isolation.html"
    kind: docs
  - title: "Dokumentacja Pythona: sqlite3, Transaction control"
    url: "https://docs.python.org/3/library/sqlite3.html"
    kind: docs
---

**Cel lekcji:** pisać operacje na bazie, które nie zostawiają danych w połowie zmienionych i nie gubią zmian,
gdy działa wiele żądań naraz. Pytania o ACID, poziomy izolacji i „jak zrobić przelew” są klasyką rozmów
backendowych.

## Transakcja i ACID

**Transakcja** to grupa operacji, która wykonuje się w całości albo wcale. Przelew 100 zł to dwa UPDATE-y
(odjęcie i dodanie); bez transakcji awaria między nimi zostawiłaby pieniądze „w powietrzu”.

```sql
BEGIN;
UPDATE konta SET saldo = saldo - 100 WHERE id = 1;
UPDATE konta SET saldo = saldo + 100 WHERE id = 2;
COMMIT;          -- albo ROLLBACK, żeby wszystko cofnąć
```

Gwarancje transakcji to **ACID**:
- **Atomicity** (niepodzielność): wszystko albo nic. Błąd w połowie i `ROLLBACK` cofają całość.
- **Consistency** (spójność): transakcja przeprowadza bazę z jednego poprawnego stanu w inny. Reguły typu
  `CHECK (saldo >= 0)`, klucze obce i unikalność nie mogą zostać złamane.
- **Isolation** (izolacja): równoległe transakcje nie widzą nawzajem swoich niezatwierdzonych zmian, a wynik
  przypomina wykonanie po kolei. Jak bardzo, zależy od **poziomu izolacji**.
- **Durability** (trwałość): po `COMMIT` dane przetrwają awarię procesu czy zasilania. Baza zapisuje zmiany
  najpierw do dziennika (journal, WAL: write-ahead log) na dysku.

:::match{id=acid}
question: "Dopasuj literę ACID do sytuacji, przed którą chroni"
pairs:
  - {left: "Atomicity", right: "serwer pada między odjęciem a dodaniem kwoty przy przelewie"}
  - {left: "Consistency", right: "operacja zostawiłaby ujemne saldo mimo reguły CHECK"}
  - {left: "Isolation", right: "raport widzi przelew zrobiony tylko w połowie przez inną transakcję"}
  - {left: "Durability", right: "po potwierdzeniu zamówienia wyłącza się zasilanie"}
explanation: "Na rozmowie dobrze jest podać każdą literę z przykładem, a przy I od razu dodać, że izolacja ma poziomy i domyślnie nie jest pełna."
:::

## Transakcje w sqlite3

Moduł `sqlite3` w domyślnym trybie (zgodnym ze starszymi wersjami) **sam otwiera transakcję** przed pierwszym
`INSERT`, `UPDATE`, `DELETE` lub `REPLACE`. Zmiany są widoczne dla innych połączeń dopiero po `db.commit()`,
a `db.rollback()` je cofa. Zamknięcie połączenia bez `commit()` porzuca zmiany. Od Pythona 3.12 jest też
atrybut i parametr `autocommit` (np. `sqlite3.connect(..., autocommit=False)`), który ustawia zachowanie zgodne
z PEP 249: transakcja jest otwarta zawsze.

Najwygodniejszy jest **menedżer kontekstu połączenia**:

```python
with db:                     # na wyjściu: commit, a przy wyjątku rollback
    db.execute("UPDATE konta SET saldo = saldo - ? WHERE id = ?", (kwota, z))
    db.execute("UPDATE konta SET saldo = saldo + ? WHERE id = ?", (kwota, na))
```

Uwaga: `with db:` **nie zamyka** połączenia, tylko kończy transakcję. Wyjątek po wycofaniu leci dalej.

:::code_output{id=with-rollback}
code: |
  import sqlite3

  db = sqlite3.connect(":memory:")
  db.execute("CREATE TABLE konta (id INTEGER PRIMARY KEY,"
             " saldo INTEGER CHECK (saldo >= 0))")
  db.execute("INSERT INTO konta VALUES (1, 100), (2, 0)")
  db.commit()
  try:
      with db:
          db.execute("UPDATE konta SET saldo = saldo + 150 WHERE id = 2")
          db.execute("UPDATE konta SET saldo = saldo - 150 WHERE id = 1")
  except sqlite3.IntegrityError:
      print("odrzucone")
  print(db.execute("SELECT saldo FROM konta ORDER BY id").fetchall())
answer: |
  odrzucone
  [(100,), (0,)]
distractors: ["odrzucone\n[(100,), (150,)]", "[(-50,), (150,)]", "odrzucone\n[(-50,), (150,)]"]
why: "Drugi UPDATE łamie CHECK i rzuca IntegrityError. `with db:` wycofuje całą transakcję, więc także już wykonane dodanie 150 do konta 2 znika."
:::

:::find_bug{id=commit-po-bledzie}
question: "Po nieudanym przelewie konto 2 ma 150 zł, a konto 1 dalej 100 zł. Która linia na to pozwala?"
code: |
  try:
      db.execute("UPDATE konta SET saldo = saldo + 150 WHERE id = 2")
      db.execute("UPDATE konta SET saldo = saldo - 150 WHERE id = 1")
      db.commit()
  except sqlite3.IntegrityError:
      print("odrzucone")
  db.commit()
bug_lines: [7]
fix: "W bloku `except` wywołaj `db.rollback()` (a ostatni `commit()` usuń), albo zamień całość na `with db:`."
why: "Błąd drugiego UPDATE przerywa tylko tę instrukcję, a transakcja z wykonanym pierwszym UPDATE dalej jest otwarta. Końcowy `commit()` zatwierdza połowę przelewu. Na danych z poprzedniego pytania wynik to [(100,), (150,)]."
:::

## Anomalie współbieżności i poziomy izolacji

Pełna izolacja (jakby transakcje szły po kolei) jest kosztowna, więc bazy pozwalają wybrać kompromis. Anomalie,
o które pytają:
- **dirty read**: czytasz zmiany innej transakcji, których ona jeszcze nie zatwierdziła (a może wycofać),
- **non-repeatable read**: dwa odczyty tego samego wiersza w jednej transakcji dają różne wartości, bo ktoś
  w międzyczasie zatwierdził zmianę,
- **phantom read**: to samo zapytanie z warunkiem zwraca drugi raz inny **zbiór** wierszy (ktoś dodał pasujący),
- **lost update**: dwie transakcje czytają tę samą wartość, każda zapisuje swoją wersję, jedna zmiana przepada,
- **serialization anomaly** (np. write skew): wynik nie odpowiada żadnemu wykonaniu transakcji po kolei.

Poziomy z normy SQL, od najsłabszego: **Read Uncommitted**, **Read Committed**, **Repeatable Read**,
**Serializable**. Konkretne bazy różnią się szczegółami:
- **PostgreSQL**: domyślnie **Read Committed**. Read Uncommitted działa tam jak Read Committed (brak dirty
  read). Repeatable Read w PostgreSQL nie pozwala też na phantom read, a przy konflikcie zapisu zgłasza błąd
  `could not serialize access due to concurrent update` i transakcję trzeba ponowić.
- **MySQL (InnoDB)**: domyślnie **Repeatable Read**.
- **SQLite**: transakcje między połączeniami są serializowalne (jeden piszący naraz).

:::match{id=anomalie}
question: "Dopasuj anomalię do opisu"
pairs:
  - {left: "dirty read", right: "widzę cudzą zmianę, która nie została zatwierdzona"}
  - {left: "non-repeatable read", right: "ten sam wiersz czytany dwa razy ma różne wartości"}
  - {left: "phantom read", right: "to samo zapytanie zwraca inny zbiór wierszy"}
  - {left: "lost update", right: "dwie transakcje nadpisują sobie nawzajem wynik"}
explanation: "Tabela „poziom izolacji a anomalie” z dokumentacji PostgreSQL (Table 13.1) to dobra ściąga przed rozmową."
:::

:::quiz_single{id=domyslny-postgres}
question: "Jaki jest domyślny poziom izolacji w PostgreSQL i co z niego wynika?"
options:
  - {text: "Read Committed: każda instrukcja widzi dane zatwierdzone przed jej startem, więc dwa odczyty w jednej transakcji mogą się różnić", correct: true}
  - {text: "Serializable: żadne anomalie nie są możliwe", correct: false, why: "Serializable trzeba włączyć jawnie (SET TRANSACTION ISOLATION LEVEL SERIALIZABLE), bo kosztuje: część transakcji kończy się błędem i wymaga ponowienia."}
  - {text: "Repeatable Read, tak jak w MySQL", correct: false, why: "Repeatable Read to domyślny poziom InnoDB w MySQL. PostgreSQL domyślnie używa Read Committed."}
  - {text: "Read Uncommitted, więc możliwy jest dirty read", correct: false, why: "PostgreSQL nie ma dirty read na żadnym poziomie: Read Uncommitted zachowuje się tam jak Read Committed."}
explanation: "Read Committed chroni przed dirty read, ale nie przed non-repeatable read, phantom read ani lost update przy wzorcu „odczytaj, policz w aplikacji, zapisz”."
:::

## Utracona aktualizacja i jak jej zapobiec

Typowy błąd w kodzie aplikacji: przeczytaj saldo, policz nowe w Pythonie, zapisz. Dwa równoległe żądania
czytają to samo saldo i jedno nadpisuje drugie. Ochrona:

1. **Atomowy UPDATE**: niech baza policzy nową wartość. `UPDATE konta SET saldo = saldo - ? WHERE id = ? AND
   saldo >= ?`, a potem sprawdź `cursor.rowcount` (0 oznacza brak środków). Najprostsze i najczęściej wystarcza.
2. **Blokada pesymistyczna**: `SELECT ... FOR UPDATE` (PostgreSQL, MySQL) blokuje wiersz do końca transakcji;
   inni czekają. W SQLite odpowiednikiem jest `BEGIN IMMEDIATE`, który od razu bierze blokadę zapisu.
3. **Blokada optymistyczna**: kolumna `wersja`. `UPDATE ... SET ..., wersja = wersja + 1 WHERE id = ? AND
   wersja = ?`. Jeśli ktoś zmienił wiersz w międzyczasie, `rowcount` wynosi 0 i aplikacja ponawia operację albo
   zgłasza konflikt (HTTP 409). Dobre, gdy konflikty są rzadkie, np. edycja dokumentu.
4. **Serializable** z ponawianiem transakcji przy błędzie serializacji.

W Django: `F("saldo") - kwota` daje atomowy UPDATE, a `select_for_update()` blokadę pesymistyczną.

:::code_output{id=lost-update}
code: |
  import sqlite3, tempfile, os

  sciezka = os.path.join(tempfile.mkdtemp(), "bank.db")
  a = sqlite3.connect(sciezka)
  a.execute("CREATE TABLE konta (id INTEGER PRIMARY KEY, saldo INTEGER)")
  a.execute("INSERT INTO konta VALUES (1, 100)")
  a.commit()
  b = sqlite3.connect(sciezka)

  saldo_a = a.execute("SELECT saldo FROM konta").fetchone()[0]
  saldo_b = b.execute("SELECT saldo FROM konta").fetchone()[0]
  a.execute("UPDATE konta SET saldo = ?", (saldo_a + 50,))
  a.commit()
  b.execute("UPDATE konta SET saldo = ?", (saldo_b + 30,))
  b.commit()
  print(a.execute("SELECT saldo FROM konta").fetchone()[0])
answer: "130"
distractors: ["180", "150", "100"]
why: "Oba połączenia przeczytały 100. A zapisuje 150, potem B zapisuje swoje 100 + 30 = 130 i wpłata 50 przepada. Z atomowym `SET saldo = saldo + 50` i `saldo = saldo + 30` wynik to 180."
:::

:::code_output{id=optymistyczna}
code: |
  import sqlite3
  db = sqlite3.connect(":memory:")
  db.execute("CREATE TABLE art (id INT, tresc TEXT, wersja INT)")
  db.execute("INSERT INTO art VALUES (1, 'v0', 1)")

  def zapisz(tresc, wersja):
      kur = db.execute(
          "UPDATE art SET tresc = ?, wersja = wersja + 1"
          " WHERE id = 1 AND wersja = ?", (tresc, wersja))
      return kur.rowcount

  print(zapisz("Ala", 1), zapisz("Ola", 1))
  print(db.execute("SELECT tresc, wersja FROM art").fetchone())
answer: |
  1 0
  ('Ala', 2)
distractors: ["1 1\n('Ola', 3)", "1 1\n('Ola', 2)", "0 1\n('Ola', 2)"]
why: "Obie edycje zaczęły od wersji 1. Pierwsza zmienia wiersz i podbija wersję na 2. Druga ma już nieaktualną wersję, więc jej warunek nic nie dopasowuje i `rowcount` to 0: aplikacja wie o konflikcie i nie nadpisuje cudzej zmiany."
:::

## Sprawdź się

:::quiz_multi{id=zapobieganie-lost-update}
question: "Endpoint „zwiększ licznik polubień” robi `n = SELECT likes`, potem `UPDATE ... SET likes = n + 1`. Pod obciążeniem licznik gubi polubienia. Co to naprawi?"
options:
  - {text: "`UPDATE posty SET likes = likes + 1 WHERE id = ?`", correct: true, why: "Odczyt i zapis dzieją się w jednej instrukcji w bazie, która blokuje wiersz na czas zmiany."}
  - {text: "`SELECT likes ... FOR UPDATE` w tej samej transakcji przed UPDATE", correct: true, why: "Druga transakcja czeka na zwolnienie blokady i czyta już nową wartość."}
  - {text: "Kolumna `wersja` i ponawianie, gdy UPDATE z warunkiem na wersję zmieni 0 wierszy", correct: true, why: "Blokada optymistyczna wykrywa konflikt i pozwala go ponowić."}
  - {text: "Indeks na kolumnie `likes`", correct: false, why: "Indeks przyspiesza wyszukiwanie, ale nie zmienia tego, że dwie transakcje czytają tę samą starą wartość."}
  - {text: "Odczytanie `likes` dwa razy i porównanie wyników", correct: false, why: "Między porównaniem a zapisem dalej może wejść inna transakcja. To ten sam wyścig, tylko rzadszy."}
:::

:::true_false{id=postgres-dirty-read}
statement: "W PostgreSQL ustawienie poziomu Read Uncommitted pozwala czytać niezatwierdzone zmiany innych transakcji (dirty read)."
answer: false
why: "Dokumentacja PostgreSQL mówi, że Read Uncommitted działa tam jak Read Committed. Dirty read nie jest w PostgreSQL możliwy na żadnym poziomie. W innych bazach bywa inaczej, dlatego zawsze sprawdzaj dokumentację konkretnej bazy."
:::

:::cloze{id=luka-acid}
text: "Litera D w ACID to {{c1::durability}}: po COMMIT dane przetrwają awarię, bo baza najpierw zapisuje zmiany do {{c2::dziennika}} na dysku. Domyślny poziom izolacji InnoDB w MySQL to {{c3::Repeatable Read}}."
accept: {c1: ["trwałość", "Durability"], c2: ["WAL", "journal", "logu", "write-ahead log", "dziennika zapisu"], c3: ["REPEATABLE READ", "repeatable read", "repeatable-read"]}
explanation: "Dziennik (WAL w PostgreSQL i SQLite w trybie WAL, redo log w InnoDB) pozwala po awarii odtworzyć zatwierdzone zmiany i odrzucić niezatwierdzone."
:::

:::flashcard{id=fiszka-przelew}
front: "Jak bezpiecznie zaimplementować przelew między kontami w SQL?"
back: "Jedna transakcja. Odjęcie atomowym UPDATE z warunkiem: `SET saldo = saldo - :k WHERE id = :z AND saldo >= :k`; gdy rowcount = 0, brak środków i ROLLBACK. Potem `SET saldo = saldo + :k WHERE id = :na`, wpis do historii i COMMIT. Każdy błąd: ROLLBACK. Przy blokowaniu wielu wierszy bierz je w stałej kolejności (np. po id), żeby uniknąć zakleszczeń."
:::

## Praktyka

Zadanie robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Testy uruchamiają przelewy z kilku wątków naraz, każdy z własnym połączeniem do tej samej bazy, i sprawdzają,
że żadna złotówka nie zginęła.

:::task{ref=tasks/t1-przelew}
:::

### Po angielsku (2 min, na głos)

Opowiedz, jak unikasz utraconej aktualizacji. Zwroty: *"I'd let the database do the arithmetic in a single
UPDATE"*, *"check the affected row count"*, *"use SELECT FOR UPDATE for pessimistic locking"*, *"optimistic
locking with a version column and retry on conflict"*, *"Postgres defaults to read committed"*.
