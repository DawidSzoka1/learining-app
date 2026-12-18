---
id: py05-sql.l01
title: "SELECT, JOIN, GROUP BY i NULL"
estimated_minutes: 45
objectives:
  - "Znam logiczną kolejność wykonania zapytania i wiem, czym różni się WHERE od HAVING"
  - "Dobieram INNER i LEFT JOIN i nie gubię wierszy przez warunek w złym miejscu"
  - "Przewiduję zachowanie NULL w porównaniach i funkcjach agregujących"
  - "Piszę zapytanie „top N w grupie” funkcją okna i przekazuję parametry bez SQL injection"
sources:
  - title: "Dokumentacja Pythona: sqlite3"
    url: "https://docs.python.org/3/library/sqlite3.html"
    kind: docs
  - title: "SQLite: SELECT"
    url: "https://www.sqlite.org/lang_select.html"
    kind: docs
  - title: "SQLite: Window Functions"
    url: "https://www.sqlite.org/windowfunctions.html"
    kind: docs
  - title: "PostgreSQL Tutorial: Joins Between Tables"
    url: "https://www.postgresql.org/docs/current/tutorial-join.html"
    kind: docs
---

**Cel lekcji:** pisać zapytania, które zwracają dokładnie to, co trzeba, i rozumieć typowe pułapki: gubienie
wierszy przy JOIN, NULL w warunkach, liczenie przy LEFT JOIN. Zadania SQL to stały element rozmów
backendowych (LeetCode ma osobną kategorię „Database”).

Wszystkie przykłady uruchomisz w Pythonie przez moduł `sqlite3` z biblioteki standardowej:

```python
import sqlite3
db = sqlite3.connect(":memory:")       # baza w pamięci, znika po zamknięciu
db.execute("CREATE TABLE k (id INTEGER PRIMARY KEY, imie TEXT)")
db.execute("INSERT INTO k (imie) VALUES (?)", ("Ala",))   # parametr ?
print(db.execute("SELECT * FROM k").fetchall())           # [(1, 'Ala')]
```

## Kolejność wykonania zapytania

Zapytanie piszesz w kolejności `SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... ORDER BY ... LIMIT`,
ale baza **logicznie** wykonuje je inaczej:

1. `FROM` i `JOIN`: zbuduj zbiór wierszy,
2. `WHERE`: odfiltruj pojedyncze wiersze,
3. `GROUP BY`: połącz wiersze w grupy,
4. `HAVING`: odfiltruj całe grupy (tu można użyć `COUNT`, `SUM`...),
5. `SELECT`: policz wyrażenia i nadaj aliasy,
6. `ORDER BY`: posortuj,
7. `LIMIT` / `OFFSET`: wytnij fragment.

Z tego wynika większość reguł: w `WHERE` nie ma jeszcze grup, więc nie użyjesz tam `COUNT(*)`; alias z `SELECT`
w standardowym SQL nie jest widoczny w `WHERE` (SQLite akurat na to pozwala, PostgreSQL nie). Bez `ORDER BY`
kolejność wierszy **nie jest gwarantowana**, nawet jeśli „zawsze” wychodzi tak samo.

:::order{id=kolejnosc-logiczna}
question: "Ułóż etapy w kolejności, w jakiej baza logicznie wykonuje zapytanie"
steps:
  - "FROM i JOIN"
  - "WHERE"
  - "GROUP BY"
  - "HAVING"
  - "SELECT"
  - "ORDER BY"
  - "LIMIT"
explanation: "Filtr na wierszach (WHERE) działa przed grupowaniem, filtr na grupach (HAVING) po nim. Sortowanie i LIMIT są na samym końcu, dlatego `ORDER BY` może używać aliasów z SELECT."
:::

:::quiz_single{id=where-having}
question: "Chcesz klientów, którzy złożyli więcej niż 3 zamówienia w 2026 roku. Gdzie trafiają warunki?"
options:
  - {text: "Rok w WHERE, liczba zamówień w HAVING COUNT(*) > 3", correct: true}
  - {text: "Oba warunki w WHERE", correct: false, why: "W WHERE nie ma jeszcze grup, więc `COUNT(*)` jest tam niedozwolone (błąd „misuse of aggregate”)."}
  - {text: "Oba warunki w HAVING", correct: false, why: "Zadziała tylko, jeśli rok jest kolumną grupującą, a i tak najpierw zgrupuje wszystkie lata. Filtr na pojedynczych wierszach należy do WHERE: mniej pracy i jasna intencja."}
  - {text: "Rok w HAVING, liczba w WHERE", correct: false, why: "Odwrotnie: agregat w WHERE jest błędem składni."}
explanation: "WHERE filtruje wiersze przed grupowaniem, HAVING filtruje grupy po policzeniu agregatów."
:::

## JOIN: INNER i LEFT

- `INNER JOIN` (albo samo `JOIN`): tylko pary wierszy, dla których warunek `ON` jest spełniony. Klient bez
  zamówień **znika** z wyniku.
- `LEFT JOIN`: wszystkie wiersze z lewej tabeli. Gdy po prawej nie ma pasującego wiersza, kolumny prawej tabeli
  mają wartość `NULL`.
- `RIGHT JOIN` i `FULL OUTER JOIN` to odpowiednio lustro LEFT i suma obu (SQLite ma je od wersji 3.39).
- `CROSS JOIN`: każdy z każdym (iloczyn kartezjański). Zapomniany warunek złączenia daje właśnie to.

Klient „bez zamówień” to wzorzec: `LEFT JOIN` i `WHERE z.id IS NULL` (anti-join), albo `NOT EXISTS`.

Pułapka: warunek na **prawej** tabeli umieszczony w `WHERE` po `LEFT JOIN` odrzuca wiersze z `NULL`, czyli
zamienia LEFT JOIN w INNER JOIN. Jeśli warunek ma tylko wybierać pasujące wiersze z prawej strony, należy do `ON`.

:::code_output{id=count-left-join}
code: |
  import sqlite3
  db = sqlite3.connect(":memory:")
  db.executescript("""
  CREATE TABLE k (id INT, imie TEXT);
  CREATE TABLE z (id INT, k_id INT, kwota INT);
  INSERT INTO k VALUES (1,'Ala'),(2,'Ola'),(3,'Ewa');
  INSERT INTO z VALUES (1,1,100),(2,1,50),(3,2,70);
  """)
  for r in db.execute("""
      SELECT k.imie, COUNT(*) FROM k
      LEFT JOIN z ON z.k_id = k.id
      GROUP BY k.id ORDER BY k.id"""):
      print(r)
answer: |
  ('Ala', 2)
  ('Ola', 1)
  ('Ewa', 1)
distractors: ["('Ala', 2)\n('Ola', 1)\n('Ewa', 0)", "('Ala', 2)\n('Ola', 1)"]
why: "Ewa nie ma zamówień, ale LEFT JOIN zostawia dla niej jeden wiersz z NULL-ami po prawej. `COUNT(*)` liczy wiersze, więc daje 1. Poprawnie: `COUNT(z.id)`, które pomija NULL i daje 0."
:::

:::find_bug{id=left-join-where}
question: "Raport ma pokazać WSZYSTKICH klientów i ich zamówienia powyżej 60 zł (klient bez takich zamówień z NULL). Ewa nie pojawia się w wyniku. Która linia?"
code: |
  SELECT k.imie, z.kwota
  FROM k
  LEFT JOIN z ON z.k_id = k.id
  WHERE z.kwota > 60
  ORDER BY k.id;
bug_lines: [4]
fix: "Przenieś warunek do złączenia: `LEFT JOIN z ON z.k_id = k.id AND z.kwota > 60` (bez WHERE)."
why: "Dla Ewy LEFT JOIN daje `z.kwota = NULL`, a `NULL > 60` nie jest prawdą, więc WHERE odrzuca ten wiersz. Na danych z poprzedniego pytania wynik to (Ala, 100), (Ola, 70). Z warunkiem w ON: (Ala, 100), (Ola, 70), (Ewa, None)."
:::

## NULL: logika trójwartościowa

`NULL` oznacza „brak wartości / nieznane”. Każde porównanie z NULL daje **NULL** (nie `TRUE` i nie `FALSE`),
a `WHERE` przepuszcza tylko wiersze z wynikiem `TRUE`. Stąd:
- `x = NULL` nigdy nie jest prawdą. Do sprawdzania służą `x IS NULL` i `x IS NOT NULL`,
- `miasto != 'Gdansk'` **pomija** wiersze, gdzie miasto to NULL,
- `1 + NULL` to NULL, `NULL = NULL` to NULL,
- `NOT IN (lista z NULL)` nie zwraca nic (bo `x != NULL` jest nieznane). Bezpieczniej `NOT EXISTS`.

Agregaty: `COUNT(*)` liczy wiersze, a `COUNT(kolumna)`, `SUM`, `AVG`, `MIN`, `MAX` **pomijają NULL**. `SUM`
z samych NULL-i (albo z pustego zbioru) to NULL, nie 0. Gdy chcesz 0, użyj `COALESCE(SUM(x), 0)`.

:::code_output{id=null-rozne}
code: |
  import sqlite3
  db = sqlite3.connect(":memory:")
  db.executescript("""
  CREATE TABLE k (imie TEXT, miasto TEXT);
  INSERT INTO k VALUES ('Ala','Gdansk'),('Ola','Krakow'),
                       ('Ewa',NULL);
  """)
  q = "SELECT imie FROM k WHERE miasto != 'Gdansk'"
  print([r[0] for r in db.execute(q)])
answer: "['Ola']"
distractors: ["['Ola', 'Ewa']", "['Ewa']", "[]"]
why: "Dla Ewy `NULL != 'Gdansk'` daje NULL, a nie TRUE, więc wiersz odpada. Żeby go zachować: `WHERE miasto != 'Gdansk' OR miasto IS NULL`."
:::

:::quiz_multi{id=agregaty-null}
question: "Kolumna `x` ma wartości 1, NULL, 3. Które wyniki są prawdziwe?"
options:
  - {text: "COUNT(*) = 3", correct: true, why: "Liczy wiersze, niezależnie od wartości."}
  - {text: "COUNT(x) = 2", correct: true, why: "COUNT(kolumna) pomija NULL."}
  - {text: "AVG(x) = 2", correct: true, why: "Średnia z (1 + 3) / 2, bo NULL jest pomijany, a nie liczony jako 0."}
  - {text: "SUM(x) = NULL, bo jedna wartość jest NULL", correct: false, why: "Agregaty pomijają NULL, więc SUM to 4. NULL wychodzi dopiero wtedy, gdy wszystkie wartości są NULL albo zbiór jest pusty."}
  - {text: "AVG(x) = 1.33", correct: false, why: "To byłoby (1 + 0 + 3) / 3, czyli traktowanie NULL jak 0. SQL tak nie liczy."}
:::

## GROUP BY i funkcje okna

`GROUP BY` zwija grupę wierszy do **jednego** wiersza. W `SELECT` mogą wtedy być tylko kolumny grupujące
i agregaty (SQLite i MySQL w starszych trybach są pobłażliwe i zwrócą „jakąś” wartość, PostgreSQL zgłosi błąd).

Gdy potrzebujesz agregatu **obok** każdego wiersza, a nie zamiast niego, służą do tego **funkcje okna**
(window functions), dostępne w SQLite od 3.25, w PostgreSQL i MySQL 8:

```sql
SELECT imie, dzial, pensja,
       AVG(pensja) OVER (PARTITION BY dzial) AS srednia_dzialu,
       ROW_NUMBER() OVER (PARTITION BY dzial ORDER BY pensja DESC) AS nr
FROM pracownicy;
```

`PARTITION BY` dzieli na grupy (jak GROUP BY, ale bez zwijania), `ORDER BY` w nawiasie ustala kolejność wewnątrz
grupy. Klasyczne zadanie „top N w każdej grupie” (np. LeetCode „Department Top Three Salaries”) to
`ROW_NUMBER()` albo `DENSE_RANK()` w podzapytaniu i filtr `WHERE nr <= N` na zewnątrz. Filtr musi być piętro
wyżej, bo funkcje okna liczą się na etapie SELECT, po WHERE.

`ROW_NUMBER` numeruje 1, 2, 3 nawet przy remisach; `RANK` daje remisom ten sam numer i robi dziurę (1, 1, 3);
`DENSE_RANK` daje ten sam numer bez dziury (1, 1, 2).

:::code_output{id=top-w-grupie}
code: |
  import sqlite3
  db = sqlite3.connect(":memory:")
  db.executescript("""
  CREATE TABLE p (imie TEXT, dzial TEXT, pensja INT);
  INSERT INTO p VALUES ('Ala','IT',9000),('Ola','IT',12000),
    ('Ewa','HR',7000),('Iza','HR',8000),('Jan','IT',10000);
  """)
  q = """
  SELECT imie FROM (
    SELECT imie, dzial, ROW_NUMBER() OVER (
      PARTITION BY dzial ORDER BY pensja DESC) AS nr
    FROM p)
  WHERE nr = 1 ORDER BY dzial"""
  print([r[0] for r in db.execute(q)])
answer: "['Iza', 'Ola']"
distractors: ["['Ola']", "['Ewa', 'Ala']", "['Ola', 'Iza']"]
why: "W każdym dziale numeracja startuje od 1 dla najwyższej pensji: HR to Iza (8000), IT to Ola (12000). Zewnętrzne ORDER BY dzial daje najpierw HR, potem IT."
:::

## Parametry zamiast sklejania napisów

Nigdy nie wklejaj danych od użytkownika do tekstu zapytania (f-string, `+`, `%`). To **SQL injection**, od lat
w czołówce listy OWASP Top 10. Zamiast tego przekazuj wartości jako **parametry**: w `sqlite3` znak `?` albo
nazwane `:nazwa`. Sterownik przesyła wartość osobno od tekstu zapytania, więc nie da się nią zmienić struktury SQL.

```python
db.execute("SELECT id FROM k WHERE imie = ?", (imie,))       # krotka, nawet dla 1 wartości
db.execute("SELECT id FROM k WHERE imie = :imie", {"imie": imie})
```

Parametrem nie podstawisz nazwy tabeli ani kolumny. Jeśli musi być zmienna (np. sortowanie po kolumnie
wybranej w UI), sprawdź ją z białą listą dozwolonych nazw.

:::find_bug{id=sql-injection}
question: "Dla `imie = \"x' OR '1'='1\"` funkcja zwraca wszystkich klientów. Która linia jest dziurą?"
code: |
  def znajdz(db, imie):
      q = f"SELECT id FROM k WHERE imie = '{imie}'"
      return db.execute(q).fetchall()
bug_lines: [2]
fix: "`return db.execute(\"SELECT id FROM k WHERE imie = ?\", (imie,)).fetchall()`"
why: "Po wklejeniu zapytanie brzmi `WHERE imie = 'x' OR '1'='1'`, a drugi warunek jest zawsze prawdziwy. Z parametrem `?` cały tekst jest traktowany jako wartość do porównania i nic nie pasuje."
:::

## Sprawdź się

:::match{id=joiny}
question: "Dopasuj zapytanie do wyniku (tabele klienci i zamowienia)"
pairs:
  - {left: "klienci JOIN zamowienia ON ...", right: "tylko klienci z co najmniej jednym zamówieniem"}
  - {left: "klienci LEFT JOIN zamowienia ON ...", right: "wszyscy klienci, bez zamówień z NULL-ami"}
  - {left: "LEFT JOIN ... WHERE zamowienia.id IS NULL", right: "tylko klienci bez zamówień"}
  - {left: "klienci CROSS JOIN zamowienia", right: "każdy klient z każdym zamówieniem"}
explanation: "Anti-join (LEFT JOIN + IS NULL albo NOT EXISTS) to częste zadanie, np. LeetCode „Customers Who Never Order”."
:::

:::true_false{id=kolejnosc-bez-order}
statement: "Jeśli zapytanie bez ORDER BY zawsze zwracało wiersze w kolejności wstawienia, można na tym polegać w kodzie produkcyjnym."
answer: false
why: "Standard SQL nie gwarantuje kolejności bez ORDER BY. Zmieni ją nowy indeks, inny plan zapytania, równoległe wykonanie albo aktualizacja bazy. Jeśli kolejność ma znaczenie, napisz ORDER BY."
:::

:::cloze{id=luka-null}
text: "Wyrażenie `NULL = NULL` daje w SQL {{c1::NULL}}, dlatego wiersze bez wartości wybiera się warunkiem IS {{c2::NULL}}. Żeby SUM z pustego zbioru dało 0, używa się funkcji {{c3::COALESCE}}."
accept: {c1: ["null", "nieznane", "UNKNOWN"], c2: ["null"], c3: ["coalesce", "IFNULL", "ifnull"]}
explanation: "SQL używa logiki trójwartościowej: TRUE, FALSE i UNKNOWN (NULL). WHERE przepuszcza tylko TRUE."
:::

:::flashcard{id=fiszka-count}
front: "Czym różnią się COUNT(*), COUNT(kolumna) i COUNT(DISTINCT kolumna)? Która wersja jest właściwa po LEFT JOIN?"
back: "COUNT(*) liczy wiersze, COUNT(kolumna) liczy wartości różne od NULL, COUNT(DISTINCT kolumna) liczy różne wartości bez NULL. Po LEFT JOIN licz kolumnę z prawej tabeli (np. COUNT(z.id)), bo wiersz „bez dopasowania” ma tam NULL i da 0, a COUNT(*) dałby 1."
:::

## Praktyka

Zadanie robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Piszesz kilka funkcji raportowych; każda ma wykonać **jedno** zapytanie SQL, a cała praca (złączenia,
grupowanie, sortowanie) ma się odbyć w bazie, a nie w Pythonie.

:::task{ref=tasks/t1-raporty}
:::

### Po angielsku (2 min, na głos)

Opowiedz, jak znajdziesz klientów bez zamówień. Zwroty: *"I'd use a left join and filter where the order id
is null"*, *"NOT EXISTS also handles nulls correctly"*, *"WHERE filters rows before grouping, HAVING filters
groups"*, *"I always pass values as bound parameters to avoid SQL injection"*.
