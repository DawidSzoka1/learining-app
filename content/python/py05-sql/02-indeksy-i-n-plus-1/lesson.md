---
id: py05-sql.l02
title: "Indeksy, plan zapytania i problem N+1"
estimated_minutes: 40
objectives:
  - "Wyjaśniam, jak indeks B-drzewa przyspiesza wyszukiwanie i ile kosztuje przy zapisie"
  - "Czytam EXPLAIN QUERY PLAN (SCAN, SEARCH, COVERING INDEX) i projektuję indeks złożony"
  - "Rozpoznaję zapytania, w których indeks nie zadziała"
  - "Wykrywam problem N+1 i usuwam go przez JOIN albo IN (select_related i prefetch_related w Django)"
sources:
  - title: "SQLite: Query Planning"
    url: "https://www.sqlite.org/queryplanner.html"
    kind: docs
  - title: "SQLite: EXPLAIN QUERY PLAN"
    url: "https://www.sqlite.org/eqp.html"
    kind: docs
  - title: "Use The Index, Luke"
    url: "https://use-the-index-luke.com/"
    kind: book
  - title: "Django: QuerySet API reference (select_related, prefetch_related)"
    url: "https://docs.djangoproject.com/en/stable/ref/models/querysets/"
    kind: docs
---

**Cel lekcji:** umieć odpowiedzieć na „to zapytanie jest wolne, co zrobisz?”. Najczęstsze przyczyny w aplikacjach
webowych to brak właściwego indeksu i problem N+1. Oba wykryjesz i naprawisz w kilka minut, jeśli wiesz, gdzie
patrzeć.

## Jak działa indeks

Bez indeksu baza, żeby znaleźć wiersze z `klient_id = 5`, musi przeczytać **całą tabelę** (full table scan),
czyli O(n). **Indeks** to osobna, posortowana struktura, najczęściej **B-drzewo** (B-tree): przechowuje wartości
kolumny w kolejności i przy każdej wskaźnik do wiersza. Wyszukanie wartości to zejście po drzewie, O(log n), a
potem odczyt kolejnych pasujących pozycji.

Ten sam porządek daje za darmo:
- zakresy (`data >= '2026-01-01'`),
- sortowanie (`ORDER BY data` bez osobnego sortowania),
- unikalność (`CREATE UNIQUE INDEX` odrzuca duplikat).

Koszt: każdy `INSERT`, `UPDATE` indeksowanej kolumny i `DELETE` musi zaktualizować **każdy** indeks tabeli,
a indeksy zajmują miejsce. Indeks na „wszystkim” spowalnia zapisy i nie pomaga odczytom, których nikt nie robi.

Na milionie wierszy w SQLite (ćwiczenie na końcu lekcji) 200 zapytań `WHERE klient_id = ?` trwało 6.8 s bez
indeksu i 0.003 s z indeksem.

:::true_false{id=indeks-zapisy}
statement: "Dodanie indeksu przyspiesza zarówno odczyty po tej kolumnie, jak i wstawianie nowych wierszy."
answer: false
why: "Wstawienie wiersza wymaga też dopisania wpisu do każdego indeksu tabeli, więc zapisy są wolniejsze. Indeks to kompromis: szybsze wybrane odczyty kosztem zapisów i miejsca."
:::

## EXPLAIN QUERY PLAN

Zamiast zgadywać, zapytaj bazę, jak zamierza wykonać zapytanie. W SQLite: `EXPLAIN QUERY PLAN <zapytanie>`
(w PostgreSQL `EXPLAIN` i `EXPLAIN ANALYZE`, w MySQL `EXPLAIN`). Najważniejsze słowa w SQLite:

- `SCAN tabela`: przegląd całej tabeli,
- `SEARCH tabela USING INDEX ix (kol=?)`: wyszukiwanie w indeksie, potem odczyt wiersza z tabeli,
- `USING COVERING INDEX`: indeks zawiera wszystkie potrzebne kolumny, tabeli w ogóle nie trzeba czytać,
- `USING INTEGER PRIMARY KEY (rowid=?)`: wyszukiwanie po kluczu głównym,
- `USE TEMP B-TREE FOR ORDER BY`: wynik trzeba osobno posortować.

**Indeks złożony** (composite) `(klient_id, data)` jest posortowany najpierw po `klient_id`, a w jego obrębie po
`data`, jak książka telefoniczna po nazwisku i imieniu. Działa dla warunków na **lewym prefiksie** kolumn:
`klient_id`, albo `klient_id` i `data`. Sam warunek na `data` go nie wykorzysta, tak jak nie znajdziesz w książce
wszystkich osób o imieniu Anna.

:::code_output{id=plan-prefiks}
code: |
  import sqlite3
  db = sqlite3.connect(":memory:")
  db.execute("CREATE TABLE z (id INTEGER PRIMARY KEY,"
             " klient_id INT, data TEXT, kwota INT)")
  db.execute("CREATE INDEX ix ON z (klient_id, data)")

  def plan(q):
      return db.execute("EXPLAIN QUERY PLAN " + q).fetchone()[3]

  print(plan("SELECT * FROM z WHERE klient_id = 5"))
  print(plan("SELECT * FROM z WHERE data = '2026-01-01'"))
  print(plan("SELECT data FROM z WHERE klient_id = 5"))
answer: |
  SEARCH z USING INDEX ix (klient_id=?)
  SCAN z
  SEARCH z USING COVERING INDEX ix (klient_id=?)
distractors: ["SEARCH z USING INDEX ix (klient_id=?)\nSEARCH z USING INDEX ix (data=?)\nSEARCH z USING COVERING INDEX ix (klient_id=?)", "SEARCH z USING INDEX ix (klient_id=?)\nSCAN z\nSEARCH z USING INDEX ix (klient_id=?)"]
why: "Pierwsze zapytanie używa lewego prefiksu indeksu. Drugie ma warunek tylko na drugiej kolumnie, więc indeks nie pomaga i jest SCAN. Trzecie potrzebuje tylko `data`, która jest w indeksie, więc tabeli nie trzeba czytać: COVERING INDEX."
:::

:::quiz_single{id=indeks-zlozony}
question: "Masz indeks `(status, data)`. Które zapytanie skorzysta z niego najlepiej?"
options:
  - {text: "WHERE status = 'nowe' AND data >= '2026-06-01'", correct: true}
  - {text: "WHERE data >= '2026-06-01'", correct: false, why: "Warunek tylko na drugiej kolumnie: indeks jest posortowany najpierw po statusie, więc daty są w nim „rozsiane”."}
  - {text: "WHERE status != 'nowe'", correct: false, why: "Nierówność wyklucza jedną wartość i zwykle pasuje do większości wierszy. Planista najczęściej wybierze wtedy przegląd tabeli."}
  - {text: "WHERE lower(status) = 'nowe'", correct: false, why: "Funkcja na kolumnie zmienia wartość, a indeks przechowuje oryginalne wartości. Pomógłby dopiero indeks na wyrażeniu `lower(status)`."}
explanation: "Reguła kciuka dla indeksu złożonego: najpierw kolumny porównywane przez równość, na końcu kolumna z zakresem albo sortowaniem."
:::

## Kiedy indeks nie zadziała

Planista nie użyje zwykłego indeksu, gdy warunek nie pozwala „zejść po drzewie”:
- **funkcja lub obliczenie na kolumnie**: `lower(email) = ...`, `kwota * 2 > 100`, `strftime('%Y', data) = '2026'`.
  Zapisz warunek tak, żeby kolumna była „goła” (`data >= '2026-01-01' AND data < '2027-01-01'`) albo zrób indeks
  na wyrażeniu,
- **LIKE z wiodącym `%`**: `email LIKE '%@gmail.com'` (nie wiadomo, od której gałęzi zacząć),
- **brak lewego prefiksu** indeksu złożonego,
- **mała selektywność**: jeśli warunek pasuje do dużej części tabeli (np. kolumna logiczna 50/50), przegląd tabeli
  bywa tańszy niż tysiące skoków przez indeks. Planista może wtedy świadomie zignorować indeks.

:::code_output{id=funkcja-na-kolumnie}
code: |
  import sqlite3
  db = sqlite3.connect(":memory:")
  db.execute("CREATE TABLE u (id INTEGER PRIMARY KEY, email TEXT)")
  db.execute("CREATE INDEX ix_email ON u (email)")
  for q in ["SELECT id FROM u WHERE email = 'a@b.pl'",
            "SELECT id FROM u WHERE lower(email) = 'a@b.pl'",
            "SELECT id FROM u WHERE email LIKE '%@b.pl'"]:
      print(db.execute("EXPLAIN QUERY PLAN " + q).fetchone()[3])
answer: |
  SEARCH u USING COVERING INDEX ix_email (email=?)
  SCAN u
  SCAN u
distractors: ["SEARCH u USING COVERING INDEX ix_email (email=?)\nSEARCH u USING COVERING INDEX ix_email (email=?)\nSCAN u", "SEARCH u USING INDEX ix_email (email=?)\nSCAN u\nSCAN u"]
why: "Tylko porównanie gołej kolumny używa indeksu. Indeks jest „pokrywający”, bo w SQLite każdy wpis indeksu zawiera też rowid, czyli tu `id`. `lower(email)` i LIKE z wiodącym % wymuszają przegląd."
:::

:::quiz_multi{id=bez-indeksu}
question: "Tabela ma indeks na `data` (tekst 'RRRR-MM-DD'). Które warunki mogą wykorzystać ten indeks?"
options:
  - {text: "`data = '2026-05-01'`", correct: true, why: "Równość na gołej kolumnie."}
  - {text: "`data >= '2026-01-01' AND data < '2027-01-01'`", correct: true, why: "Zakres na gołej kolumnie: zejście do początku i odczyt kolejnych wpisów."}
  - {text: "`strftime('%Y', data) = '2026'`", correct: false, why: "Funkcja na kolumnie: indeks przechowuje pełne daty, a nie wynik funkcji. Ten sam warunek zapisany jako zakres zadziała."}
  - {text: "`substr(data, 1, 7) = '2026-05'`", correct: false, why: "Też obliczenie na kolumnie. Odpowiednik z indeksem: `data >= '2026-05-01' AND data < '2026-06-01'`."}
:::

## Problem N+1

Najczęstszy problem wydajności w aplikacjach z ORM. Pobierasz listę N obiektów jednym zapytaniem, a potem dla
**każdego** z nich osobnym zapytaniem dociągasz powiązane dane. Razem 1 + N zapytań. Każde zapytanie to
przynajmniej jedna podróż do bazy przez sieć (często 0.5-1 ms), więc 1000 autorów to sekunda samego czekania.

W Django:

```python
for k in Ksiazka.objects.all():          # 1 zapytanie
    print(k.autor.imie)                  # +1 zapytanie na każdą książkę
```

Naprawa:
- **JOIN**: jedno zapytanie zwraca od razu wiersze z danymi powiązanymi. W Django `select_related("autor")`
  dla relacji ForeignKey i OneToOne,
- **IN**: drugie zapytanie pobiera powiązane wiersze dla wszystkich N naraz (`WHERE autor_id IN (...)`), a
  łączenie odbywa się w Pythonie. W Django `prefetch_related("ksiazki")` dla relacji odwrotnych i ManyToMany.
  Razem 2 zapytania, niezależnie od N.

Jak wykryć: licz zapytania w testach (w Django `assertNumQueries`, w `sqlite3` `set_trace_callback`), patrz w
logi SQL albo w django-debug-toolbar.

:::code_output{id=licz-zapytania}
code: |
  import sqlite3
  db = sqlite3.connect(":memory:")
  db.executescript("""
  CREATE TABLE autorzy (id INTEGER PRIMARY KEY, imie TEXT);
  CREATE TABLE ksiazki (id INTEGER PRIMARY KEY,
                        autor_id INT, tytul TEXT);
  INSERT INTO autorzy VALUES (1,'Lem'),(2,'Tokarczuk'),(3,'Sapkowski');
  INSERT INTO ksiazki VALUES (1,1,'Solaris'),(2,1,'Eden'),
    (3,2,'Bieguni'),(4,3,'Krew elfow');
  """)
  zapytania = []
  db.set_trace_callback(zapytania.append)
  for aid, imie in db.execute("SELECT id, imie FROM autorzy").fetchall():
      tytuly = db.execute("SELECT tytul FROM ksiazki WHERE autor_id = ?",
                          (aid,)).fetchall()
  print(len(zapytania))
answer: "4"
distractors: ["2", "5", "1"]
why: "Jedno zapytanie o autorów i po jednym o książki dla każdego z trzech autorów: 1 + N = 4. Przy 1000 autorów byłoby 1001."
:::

:::quiz_single{id=select-vs-prefetch}
question: "Widok Django wyświetla listę 200 zamówień i przy każdym nazwisko klienta (`zamowienie.klient`, ForeignKey). Co dodać do zapytania?"
options:
  - {text: "`Zamowienie.objects.select_related(\"klient\")`", correct: true}
  - {text: "`Zamowienie.objects.prefetch_related(\"klient\")`", correct: false, why: "Też usunie N+1 (2 zapytania zamiast 201), ale dla ForeignKey prostszy i zwykle szybszy jest jeden JOIN przez select_related."}
  - {text: "Indeks na `zamowienie.klient_id`", correct: false, why: "Indeks przyspieszy każde z 200 zapytań, ale nadal będzie ich 201. Problem to liczba podróży do bazy, nie pojedyncze wyszukiwanie."}
  - {text: "`Zamowienie.objects.all()[:200]`", correct: false, why: "Ogranicza liczbę zamówień, ale każde dalej dociąga klienta osobnym zapytaniem."}
explanation: "select_related robi JOIN (ForeignKey, OneToOne). prefetch_related robi osobne zapytanie z IN i łączy w Pythonie (relacje odwrotne, ManyToMany)."
:::

## Ćwiczenia w terminalu (na komputerze)

Zapisz jako `indeks.py` i uruchom `python3 indeks.py` (budowa tabeli trwa kilka sekund):

```python
import random, sqlite3, time

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE z (id INTEGER PRIMARY KEY, klient_id INT, kwota INT)")
rng = random.Random(1)
db.executemany("INSERT INTO z (klient_id, kwota) VALUES (?, ?)",
               ((rng.randrange(100_000), rng.randrange(1000)) for _ in range(1_000_000)))

def zmierz(opis):
    q = "SELECT SUM(kwota) FROM z WHERE klient_id = ?"
    print(opis, db.execute("EXPLAIN QUERY PLAN " + q, (1,)).fetchone()[3])
    start = time.perf_counter()
    for k in range(200):
        db.execute(q, (k,)).fetchone()
    print(f"  200 zapytań: {time.perf_counter() - start:.3f} s")

zmierz("bez indeksu:")
db.execute("CREATE INDEX ix_klient ON z (klient_id)")
zmierz("z indeksem: ")
```

Zobaczysz `SCAN z` i czas rzędu sekund, a po utworzeniu indeksu `SEARCH z USING INDEX ix_klient (klient_id=?)`
i milisekundy. Potem sprawdź plan dla `SELECT * FROM z WHERE klient_id = 1 ORDER BY kwota`: pojawi się dodatkowo
`USE TEMP B-TREE FOR ORDER BY`. Po `CREATE INDEX ix_kk ON z (klient_id, kwota)` ten wiersz znika, bo indeks
złożony od razu daje kolejność.

## Sprawdź się

:::match{id=plan-slowa}
question: "Dopasuj fragment planu SQLite do znaczenia"
pairs:
  - {left: "SCAN z", right: "przegląd całej tabeli"}
  - {left: "SEARCH z USING INDEX ix (a=?)", right: "wyszukanie w indeksie i odczyt wiersza z tabeli"}
  - {left: "USING COVERING INDEX", right: "wszystkie potrzebne kolumny są w indeksie"}
  - {left: "USE TEMP B-TREE FOR ORDER BY", right: "osobne sortowanie wyniku"}
explanation: "Pierwsza rzecz przy wolnym zapytaniu: EXPLAIN i szukanie SCAN na dużej tabeli albo dodatkowego sortowania."
:::

:::find_bug{id=n-plus-1}
question: "Funkcja zwraca poprawny wynik, ale przy 5000 autorów wykonuje 5001 zapytań. Które linie tworzą problem N+1?"
code: |
  def raport(db):
      wynik = {}
      for aid, imie in db.execute("SELECT id, imie FROM autorzy"):
          tytuly = db.execute(
              "SELECT tytul FROM ksiazki WHERE autor_id = ?", (aid,))
          wynik[imie] = [t for (t,) in tytuly]
      return wynik
bug_lines: [4, 5]
fix: "Jedno zapytanie z JOIN: `SELECT a.imie, k.tytul FROM autorzy a LEFT JOIN ksiazki k ON k.autor_id = a.id ORDER BY a.id, k.id`, a w Pythonie `wynik.setdefault(imie, [])` i dopisywanie tytułu, jeśli nie jest None."
why: "Zapytanie o książki jest w pętli po autorach, więc wykonuje się raz na autora. Na danych z przykładu (Lem i Tokarczuk) wynik to {'Lem': ['Solaris', 'Eden'], 'Tokarczuk': ['Bieguni']}, ale kosztem 1 + N zapytań."
:::

:::cloze{id=luka-btree}
text: "Indeks w większości baz to {{c1::B-drzewo}}, więc wyszukanie wartości kosztuje O({{c2::log n}}) zamiast O(n) przy przeglądzie tabeli. Indeks złożony (a, b) działa dla warunków na lewym {{c3::prefiksie}}."
accept: {c1: ["B-tree", "btree", "b-drzewo", "B+ drzewo", "B+-tree"], c2: ["log(n)", "logn", "lg n"], c3: ["prefiks"]}
explanation: "Dlatego kolejność kolumn w indeksie złożonym ma znaczenie: (klient_id, data) obsłuży „zamówienia klienta po dacie”, ale nie „wszystkie zamówienia z dnia”."
:::

:::flashcard{id=fiszka-wolne-zapytanie}
front: "Na rozmowie: „Endpoint z listą zamówień jest wolny”. Jak szukasz przyczyny?"
back: "1) Policz zapytania na żądanie (logi SQL, debug toolbar, assertNumQueries): dużo podobnych to N+1, naprawa przez JOIN/select_related albo IN/prefetch_related. 2) Dla najwolniejszych zapytań EXPLAIN (ANALYZE): SCAN dużej tabeli albo osobne sortowanie, naprawa indeksem złożonym dopasowanym do WHERE i ORDER BY. 3) Sprawdź, czy nie pobierasz zbyt wielu wierszy lub kolumn (paginacja, tylko potrzebne kolumny)."
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.

:::task{ref=tasks/t1-indeksy}
:::

:::task{ref=tasks/t2-bez-n-plus-1}
:::

### Po angielsku (2 min, na głos)

Opisz, jak przyspieszysz wolne zapytanie. Zwroty: *"First I'd check the query plan with EXPLAIN"*, *"It's doing
a full table scan"*, *"I'd add a composite index with the equality column first and the range column last"*,
*"This is an N+1 problem; I'd batch the lookups with a join or an IN query"*.
