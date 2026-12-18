---
id: d03-docker-compose.l02
title: "Healthcheck, zmienne, sekrety i profile"
estimated_minutes: 45
objectives:
  - "Wiem, dlaczego krótkie depends_on nie wystarcza, i umiem czekać na zdrową bazę przez healthcheck"
  - "Umiem podstawiać zmienne w pliku (wartości domyślne, wymagane, plik .env) i znam ich pierwszeństwo"
  - "Przekazuję hasła przez sekrety w /run/secrets zamiast zmiennych środowiskowych"
  - "Używam profili do usług uruchamianych tylko czasem"
sources:
  - title: "Docker Docs: Control startup and shutdown order in Compose"
    url: "https://docs.docker.com/compose/how-tos/startup-order/"
    kind: docs
  - title: "Docker Docs: Set, use, and manage variables in a Compose file with interpolation"
    url: "https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/"
    kind: docs
  - title: "Docker Docs: Environment variables precedence in Docker Compose"
    url: "https://docs.docker.com/compose/how-tos/environment-variables/envvars-precedence/"
    kind: docs
  - title: "Docker Docs: Manage secrets securely in Docker Compose"
    url: "https://docs.docker.com/compose/how-tos/use-secrets/"
    kind: docs
  - title: "Docker Docs: Using profiles with Compose"
    url: "https://docs.docker.com/compose/how-tos/profiles/"
    kind: docs
---
## Uruchomiony to nie znaczy gotowy
W poprzedniej lekcji widziałeś odpowiedzi `500` zaraz po starcie. Przyczyna: krótka forma `depends_on: [db]`
czeka tylko, aż kontener `db` **wystartuje**. PostgreSQL potrzebuje jeszcze kilku sekund na inicjalizację,
a w tym czasie odrzuca połączenia.

Długa forma `depends_on` pozwala wybrać warunek:

```yaml
depends_on:
  db:
    condition: service_healthy
```

- `service_started`: kontener wystartował (to samo co forma krótka).
- `service_healthy`: kontener ma status **healthy** według swojego healthchecku.
- `service_completed_successfully`: kontener **zakończył się z kodem 0**. Idealne dla jednorazowych zadań, np.
  migracji bazy, które muszą skończyć się przed startem aplikacji.

Są też dwa dodatkowe pola: `restart: true` restartuje usługę zależną, gdy Compose swoją komendą zrestartuje
lub zaktualizuje zależność, a `required: false` zamienia brak zależności z błędu w ostrzeżenie.

:::match{id=warunki-depends}
question: "Dopasuj warunek depends_on do sytuacji, w której go użyjesz"
pairs:
  - {left: "service_started", right: "zależność ma tylko istnieć, aplikacja sama ponawia połączenie"}
  - {left: "service_healthy", right: "aplikacja ma ruszyć dopiero, gdy baza przyjmuje połączenia"}
  - {left: "service_completed_successfully", right: "migracje bazy muszą się zakończyć sukcesem przed startem API"}
explanation: "Tylko service_healthy wymaga healthchecku w zależności. Bez niego Compose kończy `up` błędem `has no healthcheck configured`."
:::

## Healthcheck: jak Docker sprawdza zdrowie
Healthcheck to komenda, którą Docker regularnie uruchamia **wewnątrz** kontenera. Kod wyjścia 0 to sukces.
Dla PostgreSQL jest gotowe narzędzie `pg_isready`:

```yaml
db:
  image: postgres:18
  healthcheck:
    test: ["CMD-SHELL", "pg_isready -U app -d app"]
    interval: 5s
    timeout: 3s
    retries: 5
    start_period: 10s
```

- `test`: forma `CMD` uruchamia program bezpośrednio, a `CMD-SHELL` przez powłokę `sh` (wtedy działają `||` i zmienne).
- `interval`: co ile uruchamiać test. `timeout`: po jakim czasie uznać pojedynczy test za nieudany.
- `retries`: ile porażek **z rzędu** zmienia status na `unhealthy`.
- `start_period`: czas na rozruch; porażki w tym okresie nie liczą się do `retries`.

Status przechodzi ze `starting` w `healthy` albo `unhealthy` i widać go w `docker compose ps`.

Dwie rzeczy warte zapamiętania. Po pierwsze, sam Docker **nie restartuje** kontenera, który jest `unhealthy`;
tylko raportuje status (restart po nieudanej sondzie robi np. Kubernetes). Po drugie, healthcheck przy starcie
nie zwalnia aplikacji z ponawiania połączeń: baza może zniknąć także później, np. przy restarcie.

:::quiz_single{id=unhealthy-skutek}
question: "Healthcheck bazy ma błąd (zły port) i baza nigdy nie staje się healthy. Web ma `condition: service_healthy`. Co zrobi `docker compose up -d`?"
options:
  - {text: "Po wyczerpaniu prób zakończy się błędem `dependency failed to start`, a kontener web zostanie w stanie Created", correct: true}
  - {text: "Będzie czekać w nieskończoność", correct: false, why: "Gdy zależność dostaje status unhealthy, Compose przestaje czekać i zwraca błąd."}
  - {text: "Uruchomi web mimo to i wypisze ostrzeżenie", correct: false, why: "Warunek nie jest spełniony, więc web nie startuje; w `docker compose ps -a` ma status Created."}
explanation: "W eksperymencie z `start_period: 10s`, `interval: 5s` i `retries: 5` błąd pojawił się po około 30 sekundach. Treść ostatniej próby pokazuje `docker inspect` w polu `.State.Health.Log`."
:::

:::true_false{id=unhealthy-restart}
statement: "Gdy kontener uruchomiony przez Docker Compose dostanie status unhealthy, Docker automatycznie go zrestartuje."
answer: false
why: "Docker tylko zmienia status i zapisuje wynik testu. Polityka `restart:` reaguje na zakończenie procesu, a nie na status healthchecku."
:::

## Zmienne: podstawianie w pliku i plik .env
Compose podstawia zmienne w pliku, zanim go zinterpretuje (interpolacja). Wartości bierze z powłoki oraz
z pliku `.env` w katalogu projektu.

| Zapis | Znaczenie |
|---|---|
| `${POWITANIE}` | wartość zmiennej; pusta, gdy brak |
| `${POWITANIE:-Czesc}` | wartość domyślna, gdy zmienna nie istnieje albo jest pusta |
| `${TOKEN:?brak TOKEN}` | błąd z komunikatem, gdy zmiennej nie ma; plik się nie wczyta |
| `$$HOME` | dosłowny znak `$`: zmienną rozwinie dopiero powłoka **w kontenerze** |

Jeśli ta sama zmienna jest w powłoce i w `.env`, **wygrywa powłoka**. Plik `.env` służy więc do wartości
domyślnych dla projektu, a powłoka i CI do nadpisywania.

Uwaga na dwa różne mechanizmy o podobnych nazwach:

- plik `.env` zasila **interpolację w compose.yaml**;
- pole `env_file:` w usłudze wczytuje plik prosto do **środowiska kontenera**.

Gdy ta sama zmienna jest w `environment:` i w `env_file:`, wygrywa `environment:`. Najwyżej stoi
`docker compose run -e`, a najniżej `ENV` z obrazu.

:::cloze{id=domyslna}
text: "Żeby zmienna POWITANIE miała wartość Czesc, gdy nikt jej nie ustawi, w compose.yaml piszesz ${POWITANIE{{c1:::-}}Czesc}."
accept:
  c1: [":-", "-"]
explanation: "`:-` działa, gdy zmienna nie istnieje lub jest pusta; sam `-` tylko gdy nie istnieje. Wynik podstawienia pokaże `docker compose config`."
:::

:::quiz_single{id=powloka-env}
question: "W `.env` jest `POWITANIE=Siema`, a Ty uruchamiasz `POWITANIE=Hej docker compose up -d`. Plik ma `POWITANIE: ${POWITANIE:-Czesc}`. Jaka wartość trafi do kontenera?"
options:
  - {text: "Hej", correct: true}
  - {text: "Siema", correct: false, why: "Plik `.env` ma niższy priorytet niż zmienne ustawione w powłoce."}
  - {text: "Czesc", correct: false, why: "Wartość domyślna jest używana tylko wtedy, gdy zmiennej nie ma ani w powłoce, ani w `.env`."}
explanation: "Sprawdzone: `POWITANIE=Hej docker compose config` pokazuje `POWITANIE: Hej` mimo `.env` z inną wartością."
:::

## Sekrety: hasło w pliku, nie w zmiennej
Zmienna środowiskowa z hasłem jest wygodna, ale widać ją w `docker inspect`, w `/proc/<pid>/environ`,
często też w logach błędów i zrzutach. Compose ma do tego **sekrety** (secrets):

```yaml
services:
  db:
    image: postgres:18
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_password

secrets:
  db_password:
    file: ./db_password.txt
```

Usługa z listą `secrets` dostaje plik **`/run/secrets/<nazwa>`**. Obrazy wielu baz rozumieją konwencję
`_FILE`: zamiast `POSTGRES_PASSWORD` czytają hasło z pliku wskazanego w `POSTGRES_PASSWORD_FILE`. Własną
aplikację piszesz tak samo: czyta ścieżkę ze zmiennej i treść z pliku.

Zasady higieny: `db_password.txt` i `.env` dopisujesz do `.gitignore`, a do repozytorium wrzucasz np.
`.env.example` bez prawdziwych wartości. Sekrety lokalne w Compose to wygoda i mniej wycieków, a nie szyfrowanie:
kto ma dostęp do Dockera na tej maszynie, przeczyta plik.

:::quiz_multi{id=gdzie-wycieka}
question: "Które sposoby przekazania hasła zostawiają je widoczne w `docker inspect` kontenera albo w historii obrazu? Zaznacz wszystkie."
options:
  - {text: "`environment: DB_PASSWORD: tajne` w compose.yaml", correct: true}
  - {text: "`ENV DB_PASSWORD=tajne` w Dockerfile", correct: true}
  - {text: "`ARG` z hasłem użyty w instrukcji RUN", correct: true}
  - {text: "sekret Compose zamontowany jako `/run/secrets/db_password`", correct: false, why: "W konfiguracji kontenera jest tylko ścieżka (np. `DB_PASSWORD_FILE=/run/secrets/db_password`), a nie treść."}
explanation: "ENV i ARG trafiają do metadanych obrazu, więc wyciekają do każdego, kto ma obraz. Zmienne z environment widać w konfiguracji kontenera."
:::

## Profile i pliki nakładkowe
Nie każda usługa ma działać zawsze. Narzędzie do raportów, panel administracyjny bazy czy zestaw do debugowania
oznaczasz **profilem**:

```yaml
raport:
  image: postgres:18
  profiles: [tools]
```

- Usługi **bez** `profiles` startują zawsze.
- Usługa z profilem startuje tylko, gdy profil jest aktywny: `docker compose --profile tools up -d`.
- Gdy nazwiesz usługę wprost, np. `docker compose run --rm raport`, jej profil włącza się automatycznie.

Drugi sposób na różne warianty to **pliki nakładkowe**. Jeśli obok `compose.yaml` leży `compose.override.yaml`,
Compose scala oba pliki automatycznie. Typowy układ: `compose.yaml` z konfiguracją wspólną, a nakładka z bind
mountem kodu i trybem debug tylko na komputer programisty. Inne pliki podajesz jawnie:
`docker compose -f compose.yaml -f compose.prod.yaml up -d`; późniejszy plik nadpisuje wcześniejszy.

:::quiz_single{id=profil-domyslnie}
question: "Usługa raport ma `profiles: [tools]`. Wpisujesz samo `docker compose up -d`. Co się stanie z raportem?"
options:
  - {text: "Nie zostanie uruchomiony, bo profil tools nie jest aktywny", correct: true}
  - {text: "Zostanie uruchomiony, bo up startuje wszystkie usługi z pliku", correct: false, why: "Usługi z profilem są pomijane, dopóki ich profil nie zostanie włączony."}
  - {text: "Compose zgłosi błąd, że profil nie jest aktywny", correct: false, why: "Pominięcie nieaktywnych usług to normalne działanie, a nie błąd."}
explanation: "Profil włączysz flagą `--profile tools`, zmienną COMPOSE_PROFILES albo wywołując usługę wprost: `docker compose run --rm raport`."
:::

## Ćwiczenia w terminalu: healthcheck i sekret
Pracujesz w katalogu `compose-lab` z poprzedniej lekcji. Utwórz plik z hasłem (końcowy znak nowej linii nie
przeszkadza, bo aplikacja obcina białe znaki):
```bash
echo "tajne-haslo-lokalne" > db_password.txt
```
W `app.py` zamień funkcję `polacz` i dopisz `haslo`:
```python
from pathlib import Path


def haslo():
    plik = os.environ.get("DB_PASSWORD_FILE")
    if plik:
        return Path(plik).read_text().strip()
    return os.environ["DB_PASSWORD"]


def polacz():
    return psycopg.connect(host=os.environ["DB_HOST"], dbname="app",
                           user="app", password=haslo())
```
W `index` zamień ostatnią linię na:
```python
    return f"{os.environ.get('POWITANIE', 'Czesc')}! Wizyta nr {n}\n"
```
W `compose.yaml` usługa `web` dostaje `environment` z `DB_HOST: db`, `DB_PASSWORD_FILE: /run/secrets/db_password`
i `POWITANIE: ${POWITANIE:-Czesc}`, listę `secrets: [db_password]` oraz `depends_on` z warunkiem
`service_healthy`. Usługa `db` dostaje `POSTGRES_PASSWORD_FILE`, listę `secrets` i healthcheck z kroku o
healthchecku. Na dole pliku dodaj sekcję `secrets` z kroku o sekretach.

**a) Start z czekaniem na zdrową bazę:**
```bash
docker compose down -v && docker compose up -d --build
```
W wyjściu pojawią się linie `Container compose-lab-db-1 Waiting` i `Container compose-lab-db-1 Healthy`, a dopiero
potem `Container compose-lab-web-1 Started`.
```bash
docker compose ps
```
W kolumnie STATUS przy `db` jest `(healthy)`.

**b) Sekret jako plik:**
```bash
docker compose exec web cat /run/secrets/db_password
```
Wypisze `tajne-haslo-lokalne`.
```bash
docker inspect compose-lab-web-1 --format '{{json .Config.Env}}'
```
Widać tylko `DB_PASSWORD_FILE=/run/secrets/db_password`, bez treści hasła.

**c) Zepsuty healthcheck:** w teście dopisz `-p 9999` (zły port), potem:
```bash
docker compose down && docker compose up -d
```
Po około 30 sekundach: `dependency failed to start: container compose-lab-db-1 is unhealthy`.
```bash
docker compose ps -a
```
`db` ma `(unhealthy)`, a `web` status `Created`. Usuń `-p 9999` i uruchom `docker compose up -d` jeszcze raz.

## Ćwiczenia w terminalu: zmienne i profile
**a) Wartość domyślna i nadpisanie z powłoki:**
```bash
curl localhost:8000
```
Wypisze `Czesc! Wizyta nr ...`.
```bash
POWITANIE=Hej docker compose up -d && sleep 2 && curl localhost:8000
```
Compose odtworzy kontener web, bo zmieniła się jego konfiguracja; wynik to `Hej! Wizyta nr ...`.

**b) Plik .env kontra powłoka:**
```bash
echo "POWITANIE=Siema" > .env
```
```bash
docker compose config | grep POWITANIE
```
Wypisze `POWITANIE: Siema`.
```bash
POWITANIE=Hej docker compose config | grep POWITANIE
```
Wypisze `POWITANIE: Hej`: powłoka wygrywa z `.env`.

**c) Zmienna wymagana:** w osobnym katalogu utwórz `compose.yaml`:
```yaml
services:
  a:
    image: alpine:3.22
    command: ["sh", "-c", "echo $$ZMIENNA"]
    environment:
      ZMIENNA: ${WYMAGANA:?brak zmiennej WYMAGANA}
```
```bash
docker compose config
```
Błąd: `required variable WYMAGANA is missing a value: brak zmiennej WYMAGANA`.
```bash
WYMAGANA=ok docker compose run --rm a
```
Wypisze `ok`: `$$ZMIENNA` dotarło do kontenera jako `$ZMIENNA` i rozwinęła je powłoka w kontenerze.

**d) Profil:** wróć do `compose-lab` i dodaj usługę:
```yaml
  raport:
    image: postgres:18
    profiles: [tools]
    secrets: [db_password]
    depends_on:
      db:
        condition: service_healthy
    command:
      - sh
      - -c
      - PGPASSWORD="$$(cat /run/secrets/db_password)" psql -h db -U app -d app -c "SELECT count(*) AS wizyty FROM wizyty"
```
```bash
docker compose up -d && docker compose ps --services
```
Lista to tylko `db` i `web`.
```bash
docker compose run --rm raport
```
Wypisze tabelkę z kolumną `wizyty` i liczbą wizyt. Na koniec: `docker compose down -v`.

## Sprawdź się

:::find_bug{id=bug-healthcheck}
question: "`docker compose up` kończy się błędem `container ...-db-1 has no healthcheck configured`. Która linia jest przyczyną?"
language: yaml
code: |
  services:
    web:
      build: .
      depends_on:
        db:
          condition: service_healthy
    db:
      image: postgres:18
      environment:
        POSTGRES_PASSWORD_FILE: /run/secrets/pw
      secrets: [pw]
  secrets:
    pw:
      file: ./pw.txt
bug_lines: [6]
fix: "Dodaj do db sekcję healthcheck z testem pg_isready albo zmień warunek na service_started."
why: "Warunek service_healthy wymaga, żeby zależność miała zdefiniowany healthcheck. Obraz postgres:18 go nie ma, więc Compose nie ma czego sprawdzać i od razu zwraca błąd."
:::

:::quiz_single{id=migracje}
question: "Usługa migrate uruchamia migracje i kończy działanie. API ma wystartować dopiero po udanych migracjach. Jaki warunek dać w depends_on API?"
options:
  - {text: "`condition: service_completed_successfully` dla migrate", correct: true}
  - {text: "`condition: service_healthy` dla migrate", correct: false, why: "Kontener, który kończy działanie, nie będzie trwale healthy; poza tym potrzebny jest kod wyjścia, nie stan zdrowia."}
  - {text: "Krótka forma `depends_on: [migrate]`", correct: false, why: "Krótka forma czeka tylko na start kontenera migrate, a nie na koniec migracji."}
explanation: "Jeśli migracje skończą się kodem innym niż 0, API nie wystartuje, a `up` zwróci błąd. To bezpieczniejsze niż start na niezmigrowanej bazie."
:::

:::quiz_single{id=dolar}
question: "W compose.yaml jest `command: sh -c \"echo $$HOME\"`. Co wypisze kontener?"
options:
  - {text: "Katalog domowy użytkownika w kontenerze, np. /root", correct: true}
  - {text: "Dosłowny tekst $HOME", correct: false, why: "`$$` zamienia się w `$`, a potem powłoka `sh` w kontenerze rozwija `$HOME`."}
  - {text: "Katalog domowy z Twojego komputera", correct: false, why: "Tak byłoby przy pojedynczym `$HOME`: wtedy podstawia go Compose wartością z hosta, zanim kontener wystartuje."}
explanation: "Pojedynczy `$` rozwija Compose (z powłoki hosta lub `.env`), a podwójny `$$` przepuszcza znak dolara do kontenera."
:::

:::flashcard{id=fiszka-depends}
front: "Dlaczego `depends_on: [db]` nie chroni przed błędem połączenia z bazą i co z tym zrobić?"
back: "Krótka forma czeka tylko na start kontenera, a nie na gotowość procesu. Rozwiązanie: healthcheck w db (np. `pg_isready`) i `condition: service_healthy` w web. Aplikacja i tak powinna ponawiać połączenia, bo baza może zniknąć także później."
:::

:::flashcard{id=fiszka-sekrety}
front: "Jak przekazać hasło do kontenera w Compose bez zmiennej środowiskowej?"
back: "Sekcja `secrets` na górze pliku (np. `file: ./db_password.txt`) i lista `secrets` w usłudze. Plik pojawia się w `/run/secrets/<nazwa>`; aplikacja czyta go, a w zmiennej jest tylko ścieżka (konwencja `_FILE`). Plik z hasłem i `.env` dopisujesz do `.gitignore`."
:::
