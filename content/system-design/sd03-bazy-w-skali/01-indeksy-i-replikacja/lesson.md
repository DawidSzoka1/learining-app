---
id: sd03-bazy-w-skali.l01
title: "Indeksy i replikacja leader-follower"
estimated_minutes: 45
objectives:
  - "Wyjaśniam, jak indeks B-tree przyspiesza odczyt i ile kosztuje przy zapisie"
  - "Wiem, dla jakich warunków indeks wielokolumnowy jest najskuteczniejszy"
  - "Opisuję replikację leader-follower, różnicę między synchroniczną i asynchroniczną oraz skutki awarii lidera"
  - "Rozpoznaję anomalie wynikające z opóźnienia replikacji i znam sposoby radzenia sobie z nimi"
sources:
  - title: "PostgreSQL: Indexes, Introduction"
    url: "https://www.postgresql.org/docs/current/indexes-intro.html"
    kind: docs
  - title: "PostgreSQL: Index Types"
    url: "https://www.postgresql.org/docs/current/indexes-types.html"
    kind: docs
  - title: "PostgreSQL: Multicolumn Indexes"
    url: "https://www.postgresql.org/docs/current/indexes-multicolumn.html"
    kind: docs
  - title: "PostgreSQL: Log-Shipping Standby Servers (replikacja)"
    url: "https://www.postgresql.org/docs/current/warm-standby.html"
    kind: docs
---
## Zanim zaczniesz skalować bazę
Na rozmowie system design baza danych prawie zawsze okazuje się wąskim gardłem. Rozsądna kolejność działań:

1. **Indeksy i poprawa zapytań.** Brakujący indeks potrafi spowolnić zapytanie tysiące razy.
2. **Cache** dla często czytanych danych (poprzedni moduł).
3. **Repliki do odczytu**, gdy odczytów jest dużo więcej niż zapisów.
4. **Sharding**, gdy dane albo zapisy nie mieszczą się na jednej maszynie.

Każdy kolejny krok jest droższy i bardziej skomplikowany od poprzedniego. Ta lekcja obejmuje kroki 1 i 3.

## Indeks: jak działa
Bez indeksu baza, szukając wierszy z `klient = 123`, musi przeczytać całą tabelę (sequential scan).
To koszt O(n): dwa razy więcej wierszy, dwa razy dłuższe zapytanie.

**Indeks** to osobna struktura danych, która pozwala znaleźć wiersze bez czytania całej tabeli. W PostgreSQL
polecenie `CREATE INDEX` domyślnie tworzy indeks **B-tree**: zrównoważone drzewo, w którym klucze są
posortowane. Znalezienie wartości to zejście od korzenia do liścia, czyli koszt O(log n). Dla miliarda wierszy
to kilka poziomów drzewa zamiast miliarda porównań.

Ponieważ klucze są posortowane, B-tree obsługuje nie tylko równość, ale też porównania: `<`, `<=`, `=`,
`>=`, `>`, a także `BETWEEN` i sortowanie. Obsługuje też `LIKE 'abc%'` (wzorzec zakotwiczony na początku),
ale nie `LIKE '%abc'`, bo posortowanie po początku nie pomaga w szukaniu po końcu. Szczegół z dokumentacji
PostgreSQL: dla `LIKE` zwykły indeks działa w locale `C`; przy innym locale trzeba utworzyć indeks z klasą
operatorów `text_pattern_ops`.

Istnieją też indeksy **hash**: obsługują tylko porównanie przez równość.

:::quiz_single{id=like}
question: "Na kolumnie `email` jest indeks B-tree. Które zapytanie NIE skorzysta z niego do zawężenia wyszukiwania?"
options:
  - {text: "`WHERE email LIKE '%@gmail.com'`", correct: true}
  - {text: "`WHERE email = 'ala@example.com'`", correct: false, why: "Równość to podstawowe zastosowanie B-tree."}
  - {text: "`WHERE email LIKE 'ala%'`", correct: false, why: "Wzorzec zakotwiczony na początku odpowiada zakresowi w posortowanych kluczach, więc indeks pomaga."}
  - {text: "`WHERE email >= 'a' AND email < 'b'`", correct: false, why: "Zakres to ciągły fragment posortowanego indeksu."}
explanation: "B-tree jest posortowany według początku wartości. Szukanie po końcówce wymaga przejrzenia wszystkiego albo innego rodzaju indeksu."
:::

## Indeks: ile kosztuje
Indeks nie jest darmowy. Dokumentacja PostgreSQL mówi wprost: po utworzeniu indeksu system musi utrzymywać go
w zgodzie z tabelą, co dodaje narzut do operacji zmieniających dane, dlatego indeksy używane rzadko lub wcale
należy usuwać.

W praktyce:
- Każdy `INSERT`, a często także `UPDATE` i `DELETE`, musi zaktualizować **każdy** indeks tabeli.
  Dziesięć indeksów to dziesięć dodatkowych struktur do zmiany przy jednym zapisie.
- Indeksy zajmują miejsce na dysku i w pamięci.

Reguła: indeks dodaje się pod konkretne, częste zapytanie, a nie „na wszelki wypadek” na każdej kolumnie.
Na rozmowie powiedz, **jakie zapytania** system wykonuje najczęściej, i dopiero do nich dobierz indeksy.

Kiedy indeks nie pomaga, mimo że istnieje: gdy warunek pasuje do dużej części tabeli. Jeśli 90% zamówień ma
`status = 'zrealizowane'`, to czytanie ich przez indeks jest wolniejsze niż przeczytanie tabeli po kolei
i planer zapytań wybierze pełny odczyt.

:::true_false{id=indeks-koszt}
statement: "Dodanie indeksu na każdej kolumnie tabeli to bezpieczna optymalizacja, bo indeksy tylko przyspieszają."
answer: false
why: "Każdy indeks trzeba aktualizować przy zapisach i każdy zajmuje miejsce. Dokumentacja PostgreSQL zaleca usuwanie indeksów, z których zapytania nie korzystają."
:::

## Indeks wielokolumnowy
Indeks może obejmować kilka kolumn, np. `(klient_id, data)`. Kolejność kolumn ma znaczenie, bo wpisy są
posortowane najpierw po pierwszej kolumnie, a dopiero w jej ramach po drugiej. Tak samo jak w książce
telefonicznej: nazwiska są po kolei, a imiona po kolei tylko w obrębie jednego nazwiska.

Dokumentacja PostgreSQL ujmuje to tak: indeks wielokolumnowy B-tree jest **najskuteczniejszy, gdy warunki
dotyczą początkowych (lewych) kolumn**. Do zawężenia przeszukiwanego fragmentu indeksu zawsze służą warunki
równości na początkowych kolumnach oraz warunek nierówności na pierwszej kolumnie, która nie ma warunku równości.

Dla indeksu `(klient_id, data)`:
- `WHERE klient_id = 7` korzysta z indeksu bardzo dobrze,
- `WHERE klient_id = 7 AND data >= '2026-01-01'` korzysta bardzo dobrze,
- `WHERE data >= '2026-01-01'` (bez pierwszej kolumny) korzysta słabo albo wcale.

Uwaga na zbyt mocne uproszczenie: nie jest prawdą, że indeks „nigdy” nie zadziała bez pierwszej kolumny.
Nowe wersje PostgreSQL potrafią w niektórych przypadkach zastosować optymalizację skip scan, a baza może też
przeczytać cały indeks. Bezpieczne sformułowanie na rozmowę: taki indeks jest zaprojektowany pod zapytania
zaczynające się od lewych kolumn i tylko wtedy możesz na nim polegać.

Praktyczna zasada kolejności: najpierw kolumny porównywane przez równość, potem kolumna zakresu lub sortowania.

:::quiz_single{id=wielokolumnowy}
question: "Najczęstsze zapytanie to „ostatnie zamówienia danego klienta”: `WHERE klient_id = ? ORDER BY data DESC LIMIT 20`. Który indeks pasuje najlepiej?"
options:
  - {text: "`(klient_id, data)`", correct: true}
  - {text: "`(data, klient_id)`", correct: false, why: "Wpisy jednego klienta są wtedy rozrzucone po całym indeksie, bo indeks jest posortowany najpierw po dacie."}
  - {text: "Dwa osobne indeksy: `(data)` i `(klient_id)`", correct: false, why: "Indeks po kliencie znajdzie jego zamówienia, ale trzeba je jeszcze posortować po dacie. Jeden indeks złożony daje od razu wiersze klienta w kolejności dat."}
explanation: "Równość na pierwszej kolumnie zawęża indeks do jednego klienta, a druga kolumna daje gotową kolejność. Baza czyta 20 sąsiednich wpisów i kończy."
:::

## Ćwiczenie na komputerze: zobacz plan zapytania
Uruchom ten skrypt (wystarczy Python, używa wbudowanego SQLite). Tworzy tabelę z 500 tysiącami wierszy i pokazuje
plan tego samego zapytania bez indeksu i z indeksem.

```python
import sqlite3, time

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE zamowienia "
           "(id INTEGER PRIMARY KEY, klient INTEGER, status TEXT)")
db.executemany(
    "INSERT INTO zamowienia (klient, status) VALUES (?, ?)",
    [(i % 50000, "nowe") for i in range(500000)])
q = "SELECT count(*) FROM zamowienia WHERE klient = 123"

def pokaz():
    print(db.execute("EXPLAIN QUERY PLAN " + q).fetchall()[0][3])
    t = time.perf_counter()
    for _ in range(20):
        db.execute(q).fetchone()
    print(round((time.perf_counter() - t) / 20 * 1000, 3), "ms")

pokaz()
db.execute("CREATE INDEX idx_klient ON zamowienia (klient)")
pokaz()
```

Pierwszy plan zaczyna się od słowa `SCAN` (odczyt całej tabeli), a drugi od `SEARCH ... USING ... INDEX`.
Czas zapytania spada z kilku lub kilkunastu milisekund do ułamka milisekundy; dokładne liczby zależą od komputera.

W PostgreSQL to samo sprawdzisz poleceniem `EXPLAIN ANALYZE` przed zapytaniem: szukaj `Seq Scan` i `Index Scan`.

## Replikacja leader-follower
**Replikacja** to utrzymywanie kopii tych samych danych na kilku serwerach. Najczęstszy układ to
**leader-follower** (spotkasz też nazwy primary-replica i primary-standby):

- **Leader** (lider) przyjmuje wszystkie zapisy.
- **Followery** (repliki) dostają od lidera strumień zmian i odtwarzają je u siebie. Obsługują tylko odczyty.

Po co:
1. **Skalowanie odczytów**: odczyty rozkładasz na repliki. Zapisów replikacja nie skaluje, bo każdy zapis
   i tak musi trafić na każdą kopię.
2. **Dostępność**: gdy lider padnie, jedną z replik można awansować na lidera (failover).
3. **Kopie w innych regionach**: bliżej użytkowników i na wypadek awarii całej serwerowni.

Kluczowa decyzja to moment potwierdzenia zapisu:
- **Asynchronicznie**: lider potwierdza zapis od razu i wysyła zmianę do replik w tle. Szybko, ale replika jest
  chwilę w tyle, a przy awarii lidera ostatnie potwierdzone zapisy mogą przepaść. W PostgreSQL replikacja
  strumieniowa jest domyślnie asynchroniczna i dokumentacja ostrzega, że ilość utraconych danych jest
  proporcjonalna do opóźnienia replikacji w chwili przełączenia.
- **Synchronicznie**: lider czeka na potwierdzenie od repliki, zanim odpowie klientowi. Potwierdzony zapis
  przetrwa awarię lidera, ale każdy zapis jest wolniejszy, a gdy synchroniczna replika jest niedostępna,
  zapisy czekają.

:::quiz_single{id=repliki-zapisy}
question: "Baza nie nadąża z zapisami: lider ma procesor i dysk zajęte w 100% przez operacje INSERT. Czy dodanie pięciu replik do odczytu rozwiąże problem?"
options:
  - {text: "Nie, bo każdy zapis nadal przechodzi przez lidera, a repliki muszą odtworzyć te same zapisy", correct: true}
  - {text: "Tak, bo zapisy rozłożą się na sześć serwerów", correct: false, why: "W układzie leader-follower zapisy przyjmuje wyłącznie lider."}
  - {text: "Tak, bo repliki przejmą połowę zapisów, gdy lider jest zajęty", correct: false, why: "Repliki są tylko do odczytu. Przyjęcie zapisu przez replikę oznaczałoby rozjazd danych."}
explanation: "Repliki skalują odczyty i dostępność. Na brak przepustowości zapisu pomagają: mocniejsza maszyna, mniej indeksów, zapisy paczkami, kolejka przed bazą, a ostatecznie sharding."
:::

## Opóźnienie replikacji
Przy replikacji asynchronicznej replika jest zawsze trochę w tyle. Ta różnica to **opóźnienie replikacji**
(replication lag). Zwykle wynosi ułamek sekundy, ale pod obciążeniem albo przy problemach z siecią może
urosnąć do sekund i minut.

Dwie anomalie, o które pytają na rozmowach:

**Brak „read your own writes”.** Użytkownik zapisuje komentarz (trafia do lidera), strona się odświeża,
odczyt trafia do repliki, która jeszcze nie ma tej zmiany. Użytkownik widzi, że jego komentarz zniknął.
Dokumentacja PostgreSQL opisuje dokładnie ten przypadek: zapis na serwerze głównym i natychmiastowy odczyt
z repliki mogą dać niespójny obraz.

**Cofanie się w czasie.** Dwa kolejne odczyty trafiają do dwóch replik o różnym opóźnieniu. Pierwszy pokazuje
nowy komentarz, drugi już nie.

Sposoby radzenia sobie:
- Po zapisie przez pewien czas czytaj dane **tego użytkownika** z lidera (albo zawsze czytaj własny profil
  z lidera, a cudze z replik).
- Przypisz użytkownika do jednej repliki, żeby kolejne odczyty nie skakały między kopiami.
- Zapamiętaj pozycję ostatniego zapisu i czytaj z repliki dopiero, gdy do niej dojdzie.
- Tam, gdzie to konieczne, użyj replikacji synchronicznej. W PostgreSQL poziom `remote_apply` każe czekać,
  aż synchroniczne repliki odtworzą transakcję i będzie ona widoczna dla zapytań.

Te rozwiązania mają koszt: więcej ruchu na liderze albo wolniejsze zapisy. Dlatego stosuje się je tylko tam,
gdzie anomalia naprawdę przeszkadza.

:::quiz_single{id=read-your-writes}
question: "Użytkownik zmienia zdjęcie profilowe, a po odświeżeniu strony widzi stare. Po kilku sekundach kolejne odświeżenie pokazuje nowe. Co jest najprostszą poprawką?"
options:
  - {text: "Przez krótki czas po zapisie czytać profil tego użytkownika z lidera", correct: true}
  - {text: "Dodać więcej replik", correct: false, why: "Więcej replik nie zmniejsza opóźnienia. Problemem jest odczyt z kopii, która nie ma jeszcze zapisu."}
  - {text: "Dodać indeks na kolumnie ze zdjęciem", correct: false, why: "Zapytanie jest szybkie, tylko trafia w nieaktualną kopię."}
  - {text: "Wyłączyć replikację", correct: false, why: "Stracisz skalowanie odczytów i zapasową kopię, żeby naprawić drobną anomalię."}
explanation: "To gwarancja „read your own writes”: użytkownik zawsze widzi własne zapisy. Inni użytkownicy mogą zobaczyć zmianę sekundę później i nikomu to nie szkodzi."
:::

## Failover
Gdy lider pada, ktoś musi zdecydować, że to naprawdę awaria, wybrać replikę, awansować ją na lidera
i przekierować do niej zapisy. To **failover**. Trzy rzeczy, które mogą pójść źle:

1. **Utrata danych**: przy replikacji asynchronicznej nowy lider może nie mieć ostatnich zapisów starego.
2. **Split brain**: stary lider nie padł, tylko stracił łączność, i nadal uważa się za lidera. Dwa serwery
   przyjmują zapisy i dane się rozjeżdżają. Zapobiega się temu, wymagając zgody większości węzłów
   i odcinając starego lidera.
3. **Fałszywy alarm**: zbyt krótki limit czasu sprawia, że chwilowe spowolnienie wywołuje niepotrzebny
   failover, który sam jest ryzykowną operacją.

Na rozmowie wystarczy pokazać, że wiesz, że failover nie jest darmowy ani natychmiastowy, i wymienić te ryzyka.

## Sprawdź się

:::match{id=pojecia-repl}
question: "Dopasuj pojęcie do opisu."
explanation: "Replikacja skaluje odczyty i daje zapasową kopię; jej koszty to opóźnienie i trudny failover."
pairs:
  - {left: "Leader", right: "jedyny serwer przyjmujący zapisy"}
  - {left: "Replication lag", right: "czas, o jaki replika jest w tyle za liderem"}
  - {left: "Failover", right: "awans repliki na lidera po awarii"}
  - {left: "Split brain", right: "dwa serwery jednocześnie uważają się za lidera"}
:::

:::quiz_multi{id=sync-async}
question: "Co jest prawdą o replikacji asynchronicznej w porównaniu z synchroniczną?"
options:
  - {text: "Zapisy są potwierdzane szybciej", correct: true}
  - {text: "Awaria lidera może oznaczać utratę ostatnich potwierdzonych zapisów", correct: true}
  - {text: "Odczyt z repliki może zwrócić dane starsze niż na liderze", correct: true}
  - {text: "Gdy replika jest niedostępna, lider wstrzymuje zapisy", correct: false, why: "To cecha replikacji synchronicznej: lider czeka na potwierdzenie od repliki."}
:::

:::quiz_single{id=selektywnosc}
question: "Tabela ma 10 mln zamówień, z czego 9 mln ma `status = 'zrealizowane'`. Na kolumnie `status` jest indeks. Zapytanie `WHERE status = 'zrealizowane'` czyta mimo to całą tabelę. Dlaczego?"
options:
  - {text: "Warunek pasuje do większości wierszy, więc odczyt całej tabeli po kolei jest tańszy niż skakanie po indeksie", correct: true}
  - {text: "Indeks jest uszkodzony", correct: false, why: "To normalne zachowanie planera zapytań, a nie błąd."}
  - {text: "Indeksy B-tree nie obsługują porównania przez równość", correct: false, why: "Równość to podstawowa operacja B-tree."}
explanation: "Indeks opłaca się, gdy warunek wybiera mały ułamek wierszy. Dla `status = 'nowe'` (mało wierszy) ten sam indeks byłby użyty."
:::

:::true_false{id=lewe-kolumny}
statement: "Indeks `(a, b)` jest najskuteczniejszy dla zapytań z warunkiem na kolumnie `a` albo na `a` i `b` jednocześnie."
answer: true
why: "Wpisy są posortowane najpierw po `a`, potem po `b`. Warunki na początkowych kolumnach zawężają przeszukiwany fragment indeksu. Sam warunek na `b` nie daje takiej gwarancji."
:::

:::cloze{id=btree-cloze}
text: "Domyślny typ indeksu w PostgreSQL to {{c1::B-tree}}. Wyszukanie w nim wartości ma koszt O({{c2::log n}}), a odczyt całej tabeli bez indeksu O(n)."
accept: {c1: ["btree", "b-drzewo", "B tree"], c2: ["logn", "log(n)", "log N"]}
explanation: "B-tree jest zrównoważonym drzewem posortowanych kluczy, więc obsługuje równość, zakresy i sortowanie."
:::

:::flashcard{id=kolejnosc-bazy}
front: "Baza nie nadąża. W jakiej kolejności rozważasz rozwiązania?"
back: "1) Indeksy i poprawa zapytań. 2) Cache. 3) Repliki do odczytu (jeśli problemem są odczyty). 4) Sharding (jeśli dane albo zapisy nie mieszczą się na jednej maszynie). Każdy krok jest droższy od poprzedniego."
:::
