---
id: d03-docker-compose.l01
title: "Plik compose.yaml: usługi, sieci i wolumeny"
estimated_minutes: 40
objectives:
  - "Wiem, jaki problem rozwiązuje Compose i jak czytać plik compose.yaml"
  - "Rozumiem, jak usługi znajdują się nawzajem po nazwie w sieci projektu"
  - "Odróżniam publikowanie portu od komunikacji między kontenerami"
  - "Znam cykl życia: up, ps, logs, exec, run, down i down -v"
sources:
  - title: "Docker Docs: How Compose works (model aplikacji)"
    url: "https://docs.docker.com/compose/intro/compose-application-model/"
    kind: docs
  - title: "Docker Docs: History and development of Docker Compose"
    url: "https://docs.docker.com/compose/intro/history/"
    kind: docs
  - title: "Docker Docs: Networking in Compose"
    url: "https://docs.docker.com/compose/how-tos/networking/"
    kind: docs
  - title: "Docker Docs: Compose file reference, services"
    url: "https://docs.docker.com/reference/compose-file/services/"
    kind: docs
---
## Po co Compose
Prawdziwa aplikacja to rzadko jeden kontener. Typowy backend to serwer aplikacji, baza danych, czasem cache
i kolejka. Każdy z nich można uruchomić przez `docker run`, ale wtedy trzeba pamiętać o sieci, nazwach,
wolumenach, zmiennych i kolejności. Po tygodniu nikt nie pamięta, jakie były flagi.

**Docker Compose** rozwiązuje to jednym plikiem `compose.yaml`. Opisujesz w nim **stan docelowy**: jakie usługi
(services) mają działać, z jakich obrazów, z jakimi portami, sieciami i wolumenami. Komenda `docker compose up`
porównuje ten opis z tym, co już działa, i tworzy lub zmienia tylko to, co trzeba.

Kilka faktów, które warto znać:

- Dzisiejszy Compose to wtyczka `docker compose` (ze spacją) napisana w Go. Stara wersja 1 (`docker-compose`
  z myślnikiem, napisana w Pythonie) nie jest już wspierana. Obecna linia wersji to v5, funkcjonalnie taka sama
  jak v2; numer przeskoczył, żeby nie mylić go ze starymi formatami plików „2.x” i „3.x”.
- Format pliku opisuje otwarta **Compose Specification**. Pole `version:` na górze pliku jest przestarzałe:
  Compose je ignoruje i wypisuje ostrzeżenie `the attribute version is obsolete`.
- Domyślna nazwa pliku to `compose.yaml`. Stare nazwy `docker-compose.yml` nadal działają.

:::quiz_single{id=po-co-compose}
question: "Co najlepiej opisuje różnicę między `docker compose up` a serią komend `docker run`?"
options:
  - {text: "Compose czyta opis stanu docelowego z pliku i sam tworzy brakujące sieci, wolumeny i kontenery", correct: true}
  - {text: "Compose uruchamia kontenery w maszynie wirtualnej, a `docker run` bezpośrednio na hoście", correct: false, why: "Compose używa tego samego silnika Dockera co `docker run`; nie dodaje żadnej warstwy wirtualizacji."}
  - {text: "Compose jest potrzebny do uruchomienia więcej niż jednego kontenera naraz", correct: false, why: "Wiele kontenerów można uruchomić samym `docker run`. Compose daje powtarzalny opis w pliku, a nie nową możliwość."}
explanation: "Plik compose.yaml jest jak dokumentacja, która się wykonuje: każdy w zespole uruchamia ten sam układ jedną komendą."
:::

:::true_false{id=version-pole}
statement: "Na początku pliku compose.yaml trzeba wpisać `version: \"3.8\"`, bo inaczej Compose nie wie, jak go czytać."
answer: false
why: "Pole `version` jest przestarzałe. Obecny Compose zawsze stosuje najnowszą Compose Specification, a na widok `version` tylko wypisuje ostrzeżenie, że je ignoruje."
:::

## Anatomia pliku compose.yaml
Oto plik, który uruchomisz w ćwiczeniach: aplikacja Flask liczy wizyty w bazie PostgreSQL.

```yaml
name: compose-lab

services:
  web:
    build: .
    ports:
      - "127.0.0.1:8000:8000"
    environment:
      DB_HOST: db
      DB_PASSWORD: haslo-tylko-do-nauki
    depends_on:
      - db

  db:
    image: postgres:18
    environment:
      POSTGRES_USER: app
      POSTGRES_DB: app
      POSTGRES_PASSWORD: haslo-tylko-do-nauki
    volumes:
      - db_data:/var/lib/postgresql

volumes:
  db_data:
```

- `name` to **nazwa projektu**. Bez niej Compose bierze nazwę katalogu. Od niej pochodzą nazwy wszystkich zasobów.
- `services` to słownik usług. Klucz (`web`, `db`) jest nazwą usługi i jednocześnie **nazwą w DNS**.
- `build: .` buduje obraz z Dockerfile w bieżącym katalogu, a `image:` pobiera gotowy obraz.
- `volumes:` na górze deklaruje **wolumen nazwany** (named volume), a `volumes:` w usłudze go montuje.
- `depends_on` ustala kolejność startu. Uwaga: w tej krótkiej formie Compose czeka tylko, aż kontener `db`
  **wystartuje**, a nie aż baza będzie gotowa. Tym zajmiemy się w następnej lekcji.

Hasło wpisane wprost w plik jest tu tylko do nauki; w lekcji 2 przeniesiemy je do sekretu.

:::match{id=nazwy-zasobow}
question: "Projekt nazywa się compose-lab. Dopasuj zasób do nazwy, którą nada mu Compose."
pairs:
  - {left: "kontener usługi web", right: "compose-lab-web-1"}
  - {left: "domyślna sieć projektu", right: "compose-lab_default"}
  - {left: "wolumen db_data", right: "compose-lab_db_data"}
  - {left: "obraz zbudowany dla web", right: "compose-lab-web"}
explanation: "Prefiks z nazwą projektu izoluje projekty od siebie: dwa katalogi z identycznym plikiem compose.yaml i różnymi nazwami projektów nie zderzą się zasobami."
:::

## Sieć projektu i DNS po nazwie usługi
Przy `up` Compose tworzy sieć `<projekt>_default` typu bridge i podłącza do niej każdą usługę. W tej sieci działa
wbudowany DNS Dockera, więc kontener `web` łączy się z bazą pod adresem **`db`**, na porcie **5432**, czyli
porcie, na którym słucha proces w kontenerze.

To rozróżnienie pada na rozmowach:

- `ports: "127.0.0.1:8000:8000"` **publikuje** port na hoście: przeglądarka na Twoim komputerze wchodzi przez
  `localhost:8000`. Prefiks `127.0.0.1` sprawia, że port nie jest widoczny z innych maszyn w sieci.
- Kontenery w tej samej sieci rozmawiają ze sobą **bez** publikowania portów. Usługa `db` nie ma sekcji `ports`
  i nie powinna jej mieć: baza nie musi być dostępna z hosta.
- `localhost` wewnątrz kontenera to **ten sam kontener**, a nie host ani inny kontener.

Możesz też zdefiniować kilka sieci, żeby odciąć usługi od siebie. Kontener widzi tylko te usługi, z którymi
dzieli co najmniej jedną sieć:

```yaml
services:
  proxy:
    networks: [front]
  api:
    networks: [front, back]
  db:
    networks: [back]
networks:
  front:
  back:
```

Tutaj `proxy` rozmawia z `api`, ale nazwa `db` jest dla niego nieznana. Gdy włamywacz przejmie proxy, nie dostanie
się bezpośrednio do bazy.

:::quiz_single{id=adres-bazy}
question: "Usługa web ma połączyć się z PostgreSQL z usługi db (w compose.yaml db nie ma sekcji ports). Jaki adres i port podać?"
options:
  - {text: "Host `db`, port 5432", correct: true}
  - {text: "Host `localhost`, port 5432", correct: false, why: "W kontenerze web `localhost` to sam kontener web, a tam nie działa żadna baza."}
  - {text: "Nie da się: najpierw trzeba dodać do db `ports: \"5432:5432\"`", correct: false, why: "Publikowanie portu jest potrzebne tylko do ruchu z hosta. W sieci projektu kontenery widzą swoje porty bezpośrednio."}
explanation: "DNS Dockera w sieci projektu zamienia nazwę usługi na adres IP jej kontenera."
:::

:::find_bug{id=bug-localhost}
question: "Aplikacja web zwraca błąd „Connection refused” przy łączeniu z bazą. Która linia jest błędna?"
language: yaml
code: |
  services:
    web:
      build: .
      ports:
        - "8000:8000"
      environment:
        DB_HOST: localhost
        DB_PORT: "5432"
    db:
      image: postgres:18
bug_lines: [7]
fix: "DB_HOST: db"
why: "localhost w kontenerze web wskazuje na sam kontener web. Baza działa w innym kontenerze, osiągalnym pod nazwą usługi db."
:::

## Wolumeny i bind mounty w Compose
Dane bazy muszą przeżyć usunięcie kontenera. Dlatego `db` montuje **wolumen nazwany** `db_data`. Zasady są takie
same jak w module o Dockerze, Compose tylko zarządza ich nazwami:

- `db_data:/var/lib/postgresql` to wolumen nazwany. Docker trzyma go w swoim katalogu i nie ginie przy
  usuwaniu kontenera.
- `./src:/app/src` (ścieżka zaczyna się od `.` albo `/`) to **bind mount**: katalog z hosta wprost w kontenerze.
  Przydaje się w trakcie programowania, bo zmiany w kodzie widać od razu bez przebudowy obrazu.

Ciekawostka z obrazem `postgres:18`: od wersji 18 obraz oczekuje wolumenu w `/var/lib/postgresql` (dane trafiają
do podkatalogu z numerem wersji), a nie w `/var/lib/postgresql/data` jak w starszych wersjach. To dobry przykład,
że ścieżki montowania zawsze sprawdza się w dokumentacji konkretnego obrazu.

:::quiz_single{id=down-v}
question: "Masz dane w bazie. Która komenda je skasuje?"
options:
  - {text: "`docker compose down -v`", correct: true}
  - {text: "`docker compose down`", correct: false, why: "Samo `down` usuwa kontenery i sieć, ale zostawia wolumeny nazwane. Po ponownym `up` dane wracają."}
  - {text: "`docker compose stop`", correct: false, why: "`stop` tylko zatrzymuje kontenery; nie usuwa ani kontenerów, ani wolumenów."}
explanation: "Flaga `-v` (`--volumes`) usuwa wolumeny nazwane zadeklarowane w pliku. To częsta przyczyna „zniknięcia” lokalnej bazy."
:::

## Cykl życia: najważniejsze komendy
Wszystkie komendy wykonujesz w katalogu z plikiem `compose.yaml`:

| Komenda | Co robi |
|---|---|
| `docker compose up -d` | tworzy sieć, wolumeny i kontenery, startuje w tle (`-d`) |
| `docker compose up -d --build` | jak wyżej, ale najpierw przebudowuje obrazy z `build:` |
| `docker compose ps` | lista kontenerów projektu z portami i statusem |
| `docker compose logs -f web` | logi usługi, `-f` śledzi na bieżąco |
| `docker compose exec db psql -U app` | komenda w **działającym** kontenerze |
| `docker compose run --rm web python -V` | **nowy**, jednorazowy kontener z definicji usługi |
| `docker compose config` | pokazuje plik po scaleniu i podstawieniu zmiennych |
| `docker compose down` | zatrzymuje i usuwa kontenery oraz sieć |

Dwie pułapki. Po zmianie kodu samo `up -d` **nie przebudowuje** obrazu: kontener działa dalej ze starym kodem,
dopóki nie dodasz `--build`. A `down` zatrzymuje usługi w odwrotnej kolejności zależności: najpierw `web`, potem `db`.

:::quiz_single{id=bez-build}
question: "Zmieniasz app.py i wpisujesz `docker compose up -d`. Compose odpowiada, że kontenery są „Running”. Co pokaże aplikacja?"
options:
  - {text: "Starą wersję, bo obraz nie został przebudowany; trzeba `docker compose up -d --build`", correct: true}
  - {text: "Nową wersję, bo Compose wykrywa zmiany w plikach z build context", correct: false, why: "`up` porównuje konfigurację usług, a nie pliki źródłowe. Obraz już istnieje, więc nie jest budowany ponownie."}
  - {text: "Błąd, bo Compose nie pozwala na `up` przy działających kontenerach", correct: false, why: "`up` na działającym projekcie jest bezpieczne i niczego nie psuje; kontenery bez zmian zostają."}
explanation: "Do pracy nad kodem bez przebudowy używa się bind mountu albo `docker compose watch`, który synchronizuje pliki lub przebudowuje obraz po zmianie."
:::

:::cloze{id=config-cloze}
text: "Komenda docker compose {{c1::config}} wypisuje plik po scaleniu i podstawieniu zmiennych, więc najszybciej pokazuje literówkę w nazwie pola albo zmienną bez wartości."
accept:
  c1: ["config"]
explanation: "Uruchamiaj ją po każdej większej zmianie pliku. Pokazuje też domyślne wartości, np. `condition: service_started` w krótkiej formie depends_on."
:::

## Ćwiczenia w terminalu (na komputerze)
Potrzebujesz Dockera z wtyczką Compose (`docker compose version` wypisze wersję). Utwórz katalog `compose-lab`
i w nim cztery pliki.

`requirements.txt`:
```
flask==3.1.3
psycopg[binary]==3.3.10
```

`app.py`:
```python
import os
import psycopg
from flask import Flask

app = Flask(__name__)


def polacz():
    return psycopg.connect(host=os.environ["DB_HOST"], dbname="app",
                           user="app", password=os.environ["DB_PASSWORD"])


@app.get("/")
def index():
    with polacz() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS wizyty (id serial PRIMARY KEY)")
        conn.execute("INSERT INTO wizyty DEFAULT VALUES")
        n = conn.execute("SELECT count(*) FROM wizyty").fetchone()[0]
    return f"Czesc! Wizyta nr {n}\n"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
```

`Dockerfile`:
```dockerfile
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
CMD ["python", "app.py"]
```

`compose.yaml`: przepisz plik z kroku „Anatomia pliku compose.yaml”.

**a) Start i pierwsze wizyty:**
```bash
docker compose up -d --build
```
Na końcu zobaczysz linie `Container compose-lab-db-1 Started` i `Container compose-lab-web-1 Started`.
```bash
docker compose ps
```
Dwa kontenery; tylko `web` ma w kolumnie PORTS `127.0.0.1:8000->8000/tcp`, a `db` samo `5432/tcp`.
```bash
curl localhost:8000
```
Wypisze `Czesc! Wizyta nr 1`, a kolejne wywołanie `Wizyta nr 2`. Jeśli pierwsze dostanie błąd, odczekaj chwilę:
baza jeszcze startowała (wyjaśnienie w lekcji 2).

**b) DNS i sieć projektu:**
```bash
docker compose exec web python -c "import socket; print(socket.gethostbyname('db'))"
```
Wypisze adres IP kontenera `db` w sieci projektu, np. `172.20.0.2`.
```bash
docker network ls --filter name=compose-lab
```
Zobaczysz sieć `compose-lab_default`.

**c) Dane przeżywają down, ale nie down -v:**
```bash
docker compose down && docker compose up -d
```
```bash
curl localhost:8000
```
Licznik rośnie dalej (np. `Wizyta nr 3`): wolumen `compose-lab_db_data` został.
```bash
docker compose down -v && docker compose up -d
```
Odczekaj kilka sekund i wywołaj `curl localhost:8000`: licznik zaczyna od `Wizyta nr 1`.

**d) Wyścig przy starcie:** po `down -v` i `up -d` od razu wpisz:
```bash
for i in $(seq 1 12); do curl -s -o /dev/null -w '%{http_code} ' localhost:8000; sleep 0.25; done; echo
```
Możesz zobaczyć np. `000 000 500 500 200 200 ...`: `000` to brak odpowiedzi (Flask jeszcze nie słucha), `500` to
błąd, bo baza jeszcze nie przyjmuje połączeń. Dokładny przebieg zależy od szybkości komputera.
```bash
docker compose logs web | grep -m1 OperationalError
```
Zobaczysz `psycopg.OperationalError: connection failed: ... Connection refused`.

**e) Zmiana kodu wymaga przebudowy:** zmień w app.py `Czesc` na `Hej` i wpisz `docker compose up -d`.
`curl localhost:8000` nadal mówi `Czesc`. Dopiero `docker compose up -d --build` daje `Hej`.

Na koniec posprzątaj: `docker compose down -v`.

## Sprawdź się

:::quiz_single{id=izolacja-sieci}
question: "Usługa proxy jest tylko w sieci front, api w front i back, db tylko w back. Co się stanie, gdy w kontenerze proxy wpiszesz `ping db`?"
options:
  - {text: "Błąd `bad address 'db'`: proxy nie dzieli z db żadnej sieci, więc nie zna tej nazwy", correct: true}
  - {text: "Ping zadziała, bo wszystkie usługi projektu są w sieci default", correct: false, why: "Gdy usługa ma jawnie podane `networks`, jest podłączona tylko do nich, a nie do sieci default."}
  - {text: "Ping zadziała przez api, które przekazuje ruch między sieciami", correct: false, why: "Kontener podłączony do dwóch sieci nie jest routerem. Każda sieć jest osobnym mostem."}
explanation: "Tak buduje się warstwy: proxy widzi API, API widzi bazę, proxy nie widzi bazy. Sprawdzone komendą `docker compose exec proxy ping -c1 db`."
:::

:::quiz_single{id=exec-run}
question: "Chcesz jednorazowo uruchomić migracje bazy z obrazu usługi web, gdy aplikacja już działa. Co wybrać?"
options:
  - {text: "`docker compose run --rm web python manage.py migrate`", correct: true}
  - {text: "`docker compose up web python manage.py migrate`", correct: false, why: "`up` nie przyjmuje komendy do uruchomienia; argumenty po nazwie usługi to kolejne nazwy usług."}
  - {text: "`docker compose exec --rm web ...`", correct: false, why: "`exec` działa w istniejącym kontenerze i nie ma flagi `--rm`. Do jednorazowego kontenera służy `run`."}
explanation: "`run` tworzy nowy kontener z tej samej definicji (obraz, sieci, zmienne), a `--rm` usuwa go po zakończeniu. `exec` wchodzi do już działającego kontenera."
:::

:::order{id=kolejnosc-up}
question: "Ułóż, co robi `docker compose up -d` dla pliku z web (depends_on: db) i wolumenem db_data, uruchamianego pierwszy raz."
steps:
  - "Tworzy sieć compose-lab_default i wolumen compose-lab_db_data"
  - "Tworzy kontenery db i web"
  - "Startuje kontener db"
  - "Startuje kontener web"
explanation: "Kolejność startu wynika z depends_on. Przy `down` jest odwrotna: najpierw zatrzymywany jest web, potem db, a na końcu usuwana sieć."
:::

:::true_false{id=localhost-127}
statement: "Wpis `ports: \"127.0.0.1:8000:8000\"` sprawia, że aplikacja jest dostępna tylko z tego komputera, a nie z innych urządzeń w sieci lokalnej."
answer: true
why: "Port jest nasłuchiwany tylko na interfejsie pętli zwrotnej hosta. Sam zapis `8000:8000` nasłuchuje na wszystkich interfejsach, więc widzą go też inne maszyny."
:::

:::flashcard{id=fiszka-compose-siec}
front: "Jak kontenery w projekcie Compose znajdują się nawzajem i kiedy potrzebne jest `ports`?"
back: "Compose tworzy sieć `<projekt>_default` i podłącza do niej usługi. Wbudowany DNS Dockera rozwiązuje nazwę usługi (np. `db`) na IP kontenera; łączysz się na port procesu w kontenerze. `ports` jest potrzebne tylko do ruchu z hosta lub z zewnątrz. `localhost` w kontenerze to ten sam kontener."
:::

:::flashcard{id=fiszka-down}
front: "`stop`, `down`, `down -v`: co usuwa każda z komend?"
back: "`stop`: tylko zatrzymuje kontenery. `down`: zatrzymuje i usuwa kontenery oraz sieci projektu, wolumeny zostają. `down -v`: dodatkowo usuwa wolumeny nazwane z pliku, czyli dane bazy."
:::
