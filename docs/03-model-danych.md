# 3. Model danych

Dwie grupy danych o różnym cyklu życia:
- **Treść** (ścieżki, moduły, lekcje, elementy) pochodzi z repozytorium git. Baza trzyma jej snapshot z danego
  commita. Treść jest zawsze odtwarzalna z repo.
- **Postęp** (próby, powtórki, sesje, plan) powstaje tylko w platformie i jest backupowany.

Połączeniem są **stałe identyfikatory** elementów (`id` ze ścieżką, np. `py.basics.l03.q2`). Zmiana tekstu pytania
nie kasuje postępu. Zmiana `id` jest traktowana jak nowy element (walidator ostrzega).

## 3.1 Diagram ER

```mermaid
erDiagram
  CONTENT_RELEASE ||--o{ MODULE : "importuje"
  TRACK ||--o{ MODULE : ""
  MODULE ||--o{ LESSON : ""
  MODULE }o--o{ MODULE : "prerekwizyt"
  MODULE }o--o{ ROADMAP_TOPIC : "pokrywa"
  LESSON ||--o{ ITEM : ""
  ITEM ||--o{ HINT : ""
  PROJECT ||--o{ PROJECT_CRITERION : ""

  ITEM ||--o{ ATTEMPT : ""
  ITEM ||--o{ CARD : "generuje"
  CARD ||--o{ REVIEW_LOG : ""
  DEVICE ||--o{ REVIEW_LOG : "zapisał"
  DEVICE ||--o{ ATTEMPT : ""
  LESSON ||--o| LESSON_PROGRESS : ""
  MODULE ||--o| MODULE_PROGRESS : ""
  ITEM ||--o{ LAB_ENV : ""
  STUDY_SESSION ||--o{ ATTEMPT : ""
  STUDY_SESSION ||--o{ REVIEW_LOG : ""
  MILESTONE ||--o{ MODULE : "wymaga"
  SKILL_CHECK }o--o{ ITEM : "dowody"
  INTERVIEW_SESSION ||--o{ INTERVIEW_TURN : ""

  ITEM {
    string id PK "np. py.basics.l03.q2"
    string type "quiz_single, quiz_multi, true_false, cloze, match, order, find_bug, open, code_python, sql, devops_lab, breakfix, system_design, flashcard"
    jsonb payload "treść zależna od typu"
    string content_hash "zmiana treści bez zmiany id"
    int difficulty "1-5"
    string[] tags
  }
  CARD {
    uuid id PK
    string item_id FK
    string variant "front/back, cloze nr N"
    float stability
    float difficulty
    datetime due
    int state "0 new 1 learning 2 review 3 relearning"
    int reps
    int lapses
    datetime last_review
    bool suspended
  }
  REVIEW_LOG {
    uuid id PK "nadany na urządzeniu (idempotencja)"
    uuid card_id FK
    int rating "1 Again 2 Hard 3 Good 4 Easy"
    datetime reviewed_at "czas z urządzenia"
    int duration_ms
    string device_id FK
    bigint server_seq "nadawany przy zapisie, kursor sync"
  }
  ATTEMPT {
    uuid id PK
    string item_id FK
    datetime submitted_at
    jsonb answer
    string result "pass, fail, partial, error, timeout"
    float score "0-1"
    jsonb feedback "testy, kryteria rubryki, logi"
    int hints_used
    bool gave_up
    int duration_s
    string grader "nazwa i wersja pluginu"
  }
  LAB_ENV {
    uuid id PK
    string item_id FK
    string vm_name
    string snapshot
    string status "starting, ready, checking, destroyed, failed"
    datetime expires_at
  }
  MODULE_PROGRESS {
    string module_id PK
    string status "locked, available, in_progress, done"
    float mastery "0-1, cache przeliczany"
    datetime completed_at
  }
  DEVICE {
    string id PK
    string name
    string token_hash
    bigint last_cursor
    datetime last_sync_at
  }
```

Pozostałe tabele (bez rysowania, by diagram był czytelny): `TRACK`, `LESSON`, `HINT`, `ROADMAP_TOPIC`
(id z roadmap.sh, nazwa mapy, tytuł, rodzic), `PROJECT`, `PROJECT_CRITERION`, `LESSON_PROGRESS`,
`STUDY_SESSION` (start, koniec, urządzenie, rodzaj), `DAILY_STAT` (data, minuty, powtórki, próby, poprawne),
`MILESTONE`, `SKILL_CHECK`, `CERTIFICATE` (opcjonalne), `INTERVIEW_SESSION`, `INTERVIEW_TURN`, `STAR_STORY`,
`WEEKLY_REPORT`, `SETTING` (klucz, wartość, `updated_at`, `device_id`), `PUSH_SUBSCRIPTION`.

## 3.2 FSRS: jak liczone są powtórki

- Każdy element „do zapamiętania” daje jedną lub więcej **kart** (`CARD`): fiszka = 1 karta, luka z 3 brakami
  = 3 karty, pytanie zamknięte = 1 karta. Karty powstają automatycznie po ukończeniu lekcji
  (patrz [04-format-tresci.md](04-format-tresci.md), sekcja „Automatyczne fiszki”).
- Ocena: fiszki oceniasz sam (Again/Hard/Good/Easy). Pytania zamknięte oceniane są automatycznie:
  zła odpowiedź = `Again`, dobra po długim namyśle (> 20 s) = `Hard`, dobra = `Good`.
- Stan karty (`stability`, `difficulty`, `due`, `state`) jest **pochodną** pełnego `REVIEW_LOG`.
  Serwer może go w każdej chwili przeliczyć od zera (`learn srs rebuild`). To podstawa bezkonfliktowej synchronizacji.
- Docelowa retencja: 0,9 (ustawienie). Parametry FSRS są domyślne; po ok. 1000 powtórek uruchamiany jest
  optymalizator FSRS na Twoich logach (zadanie workera, raz w miesiącu).
- Zadania praktyczne (kod, laby) nie są kartami. Wracają do powtórki według reguły z obecnego planu:
  po 3 i 7 dniach od zaliczenia, a po porażce następnego dnia (pole `next_practice_at` w `LESSON_PROGRESS`).

## 3.3 Synchronizacja offline (szczegóły)

| Krok | Co się dzieje |
|---|---|
| Pobranie paczki | `GET /api/sync/bundle?since=<cursor>`: treść elementów mobilnych (tylko zmienione od `content_hash`), stany kart z `due` w najbliższych 14 dniach + nowe karty z limitu dziennego, `cursor = max(server_seq)` |
| Ocena offline | telefon liczy nowy stan przez `ts-fsrs` (by pokazać następną kartę) i dopisuje `REVIEW_LOG` z `uuid` w IndexedDB, w kolejce `outbox` |
| Wysłanie | `POST /api/sync/push` z listą logów; serwer robi `INSERT ... ON CONFLICT (id) DO NOTHING` (powtórne wysłanie nic nie psuje) |
| Scalanie | dla każdej karty z nowymi logami: sortowanie wszystkich logów po `reviewed_at`, przeliczenie stanu od zera |
| Odpowiedź | nowe stany kart + nowy `cursor`; telefon nadpisuje lokalne stany i czyści `outbox` |
| Ustawienia | „ostatni zapis wygrywa” po `updated_at` |

Ryzyko: zegar telefonu przestawiony. Ograniczenie: serwer odrzuca `reviewed_at` z przyszłości (> 5 min) i
starsze niż 60 dni; logi spoza okna trafiają do kwarantanny widocznej w UI.

## 3.4 Mastery, pokrycie roadmapy, prognoza

**Mastery elementu (0–1):**
- karta: `R` (retrievability, prawdopodobieństwo przypomnienia dziś) z FSRS;
- zadanie praktyczne: `1.0` przy zaliczeniu bez rozwiązania wzorcowego, `0.7` z podpowiedzią 3,
  `0.4` po zobaczeniu rozwiązania, mnożone przez spadek w czasie `0.5^(dni_od_zaliczenia / 60)`,
  podnoszony z powrotem przy powtórnym zaliczeniu.

**Mastery modułu:** średnia ważona: karty 40%, quizy 20%, praktyka 40% (wagi w `module.yaml`, bo dla
system designu praktyka waży więcej). Moduł jest „opanowany” przy mastery ≥ 0,8 i zaliczonym sprawdzianie.

**Pokrycie roadmapy:** `% tematów roadmap.sh` (z importu), które są przypisane do modułu ze statusem `done`.
Osobno dla `devops`, `linux`, `docker`, `kubernetes`, `aws`, `python`.

**Prognoza „czy jestem na kursie”:**
- plan (z [10-plan-nauki-24m.md](10-plan-nauki-24m.md)) mówi, ile modułów, zadań i projektów ma być
  gotowych w każdym tygodniu;
- tempo = mediana z ostatnich 4 tygodni;
- przewidywana data ukończenia każdego kamienia milowego = pozostała praca / tempo;
- status: 🟢 w terminie lub przed, 🟡 do 2 tygodni spóźnienia, 🔴 więcej. Raport tygodniowy mówi, co przesunąć.

**Gotowość do rekrutacji:** `SKILL_CHECK` to lista umiejętności (np. „debugowanie wolnego serwera Linuxa”,
„Deployment + Service + Ingress z pamięci”, „medium z grafów w 35 min”). Każda ma regułę oceny opartą na
wynikach (np. „≥ 3 zaliczone breakfix z tagiem `linux-perf` w ostatnich 60 dniach”). Wynik: % gotowości
na stanowisko DevOps / SRE / Platform Engineer.
