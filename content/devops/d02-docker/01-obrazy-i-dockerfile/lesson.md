---
id: d02-docker.l01
title: "Obrazy, warstwy i Dockerfile"
estimated_minutes: 45
objectives:
  - "Odróżniam obraz od kontenera i kontener od maszyny wirtualnej"
  - "Rozumiem warstwy obrazu i wiem, jak kolejność instrukcji wpływa na cache budowania"
  - "Umiem napisać Dockerfile dla aplikacji w Pythonie i wyjaśnić każdą instrukcję"
  - "Wiem, po co są .dockerignore i budowanie wieloetapowe (multi-stage)"
sources:
  - title: "Docker Docs: Understanding the image layers"
    url: "https://docs.docker.com/get-started/docker-concepts/building-images/understanding-image-layers/"
    kind: docs
  - title: "Docker Docs: Dockerfile reference"
    url: "https://docs.docker.com/reference/dockerfile/"
    kind: docs
  - title: "Docker Docs: Docker build cache"
    url: "https://docs.docker.com/build/cache/"
    kind: docs
  - title: "Docker Docs: Multi-stage builds"
    url: "https://docs.docker.com/build/building/multi-stage/"
    kind: docs
---
## Obraz, kontener i maszyna wirtualna
**Obraz (image)** to niezmienna paczka: system plików z aplikacją i jej zależnościami oraz metadane (jaką komendę
uruchomić, jakie zmienne ustawić). **Kontener (container)** to **uruchomiony proces**, który widzi ten system
plików jako swój i jest odizolowany od reszty systemu.

> Analogia z Pythonem: obraz jest jak klasa, kontener jak obiekt. Z jednego obrazu uruchomisz wiele kontenerów.

Kontener to **nie** jest mała maszyna wirtualna:

| | Maszyna wirtualna | Kontener |
|---|---|---|
| Jądro systemu | własne, w każdej maszynie | **wspólne z hostem** |
| Izolacja | sprzęt udawany przez hypervisor | mechanizmy jądra Linuksa (namespaces, cgroups) |
| Start | dziesiątki sekund | ułamek sekundy, bo to start procesu |
| Rozmiar | gigabajty | od kilku megabajtów |

Skoro kontener używa jądra hosta, obraz z Linuksem potrzebuje jądra Linuksa. Docker Desktop na Windows i macOS
uruchamia dlatego w tle małą maszynę wirtualną z Linuksem i dopiero w niej kontenery.

Obrazy leżą w **rejestrze** (registry), np. Docker Hub. Pełna nazwa obrazu to `rejestr/repozytorium:tag`,
np. `docker.io/library/python:3.14-slim`. Sam `python:3.14-slim` to skrót tej nazwy.

:::quiz_single{id=kontener-vm}
question: "Dlaczego kontener startuje dużo szybciej niż maszyna wirtualna?"
options:
  - {text: "Nie uruchamia własnego jądra ani systemu; to zwykły proces na jądrze hosta z nałożoną izolacją", correct: true}
  - {text: "Docker trzyma wszystkie kontenery w pamięci RAM na zapas", correct: false, why: "Nic takiego się nie dzieje; kontener powstaje w chwili `docker run`."}
  - {text: "Kontenery mają lżejszy hypervisor niż maszyny wirtualne", correct: false, why: "Kontenery na Linuksie w ogóle nie używają hypervisora; izolację zapewnia jądro."}
:::

## Warstwy: z czego składa się obraz
Obraz to **stos warstw (layers) tylko do odczytu**. Każda warstwa to zestaw zmian w systemie plików względem
poprzedniej: dodane, zmienione i usunięte pliki. Warstwy powstają z instrukcji Dockerfile, które zmieniają pliki
(`FROM`, `RUN`, `COPY`, `ADD`).

Gdy uruchamiasz kontener, Docker składa warstwy w jeden widok (system plików typu overlay) i dokłada na wierzch
**cienką warstwę zapisywalną**, osobną dla każdego kontenera. Zasada **copy-on-write**: gdy kontener zmienia
plik z obrazu, plik jest najpierw kopiowany do warstwy zapisywalnej i dopiero tam zmieniany. Obraz pozostaje
nietknięty.

Konsekwencje, o które pytają na rozmowach:

- **Warstwy są współdzielone.** Dziesięć obrazów na bazie `python:3.14-slim` trzyma tę bazę na dysku raz.
  Dziesięć kontenerów z jednego obrazu współdzieli wszystkie jego warstwy.
- **Usunięcie pliku w późniejszej warstwie nie zmniejsza obrazu.** Plik nadal jest w warstwie, która go dodała;
  nowa warstwa tylko go zasłania. Dlatego sprzątanie robi się w **tej samej** instrukcji `RUN`, która nabrudziła.
- **Warstwa zapisywalna ginie razem z kontenerem.** Dane, które mają przetrwać, trzyma się w wolumenach
  (następna lekcja).
- Warstwa ma identyfikator liczony z treści (digest SHA-256), tak jak obiekty w Gicie.

:::quiz_single{id=usuniecie-w-warstwie}
question: "W Dockerfile są dwie osobne instrukcje: `RUN` pobiera archiwum 500 MB, a następna `RUN rm` je usuwa. Jak to wpływa na rozmiar obrazu?"
options:
  - {text: "Obraz nadal zawiera 500 MB, bo plik jest w warstwie pierwszej instrukcji; druga tylko go ukrywa", correct: true}
  - {text: "Obraz jest mniejszy o 500 MB, bo plik został usunięty", correct: false, why: "Warstwy są niezmienne. Późniejsza warstwa nie może zmniejszyć wcześniejszej."}
  - {text: "Docker sam łączy sąsiednie instrukcje RUN w jedną warstwę", correct: false, why: "Każda instrukcja RUN tworzy osobną warstwę. Łączyć trzeba samodzielnie, np. przez `&&`."}
explanation: "Poprawnie: `RUN curl ... && tar ... && rm archiwum` w jednej instrukcji albo budowanie wieloetapowe."
:::

## Dockerfile: przepis na obraz
Dockerfile to plik tekstowy z instrukcjami wykonywanymi od góry do dołu. Przykład dla małej aplikacji we Flasku:

```dockerfile
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8000
CMD ["python", "app.py"]
```

- **`FROM`**: obraz bazowy. Wariant `slim` to Debian bez zbędnych pakietów; jest kilka razy mniejszy niż pełny.
- **`WORKDIR`**: katalog roboczy dla kolejnych instrukcji i dla uruchomionego kontenera. Tworzy go, jeśli nie istnieje.
- **`COPY`**: kopiuje pliki z kontekstu budowania (Twojego katalogu) do obrazu.
- **`RUN`**: wykonuje komendę **podczas budowania** i zapisuje wynik jako warstwę.
- **`ENV`**: ustawia zmienną środowiskową w obrazie.
- **`EXPOSE`**: tylko **dokumentuje**, na jakim porcie słucha aplikacja. Niczego nie otwiera; port publikuje
  dopiero `docker run -p`.
- **`CMD`**: domyślna komenda wykonywana **przy starcie kontenera**. Liczy się tylko ostatnia w pliku.
- **`ENTRYPOINT`**: stały program kontenera; wtedy `CMD` podaje mu domyślne argumenty, a argumenty z
  `docker run obraz ...` zastępują `CMD`.

`CMD` i `ENTRYPOINT` mają dwie formy zapisu:

- **forma exec** (tablica JSON): `CMD ["python", "app.py"]`. Program startuje bezpośrednio i ma **PID 1**.
- **forma shell** (zwykły tekst): `CMD python app.py`. Docker uruchamia `/bin/sh -c "python app.py"`, więc
  PID 1 ma powłoka, a sygnał z `docker stop` może nie dotrzeć do aplikacji.

Używaj formy exec. Dlaczego to ważne dla zatrzymywania kontenera, zobaczysz w następnej lekcji.

:::match{id=instrukcje}
question: "Dopasuj instrukcję do tego, kiedy i co robi"
pairs:
  - {left: "RUN", right: "wykonuje komendę podczas budowania i tworzy warstwę"}
  - {left: "CMD", right: "ustala domyślną komendę przy starcie kontenera"}
  - {left: "EXPOSE", right: "dokumentuje port, niczego nie publikuje"}
  - {left: "COPY", right: "przenosi pliki z kontekstu budowania do obrazu"}
explanation: "Najczęstsza pomyłka początkujących to mylenie RUN (czas budowania) z CMD (czas uruchomienia)."
:::

:::quiz_single{id=expose}
question: "Obraz ma w Dockerfile `EXPOSE 8000`. Uruchamiasz `docker run -d obraz` bez opcji `-p`. Czy `curl localhost:8000` na hoście zadziała?"
options:
  - {text: "Nie, bo port nie został opublikowany; `EXPOSE` to tylko informacja", correct: true}
  - {text: "Tak, `EXPOSE` otwiera port na hoście", correct: false, why: "Port na hoście otwiera dopiero `-p 8000:8000` (albo `-P`, które publikuje porty z EXPOSE na losowych portach hosta)."}
  - {text: "Tak, ale tylko dla użytkownika root", correct: false, why: "Uprawnienia użytkownika nie mają tu znaczenia; bez publikacji port nie jest wystawiony na hoście."}
:::

## Cache budowania: kolejność ma znaczenie
Budowanie obrazu od zera bywa wolne, więc Docker **zapamiętuje warstwy**. Przy kolejnym `docker build`
sprawdza instrukcje po kolei:

- dla `RUN`: czy tekst instrukcji jest taki sam jak poprzednio,
- dla `COPY` i `ADD`: czy **zawartość kopiowanych plików** jest taka sama.

Jeśli tak, używa gotowej warstwy (w logu zobaczysz `CACHED`). Pierwsza instrukcja, która się zmieniła,
**unieważnia cache dla siebie i wszystkich instrukcji po niej**.

Z tego wynika główna zasada pisania Dockerfile:

> Rzeczy, które zmieniają się rzadko, na górze. Rzeczy, które zmieniają się często, na dole.

Dlatego w przykładzie najpierw kopiujemy **sam** `requirements.txt` i instalujemy zależności, a dopiero potem
kopiujemy kod. Kod zmienia się co chwilę, a lista zależności rzadko. Gdy poprawisz `app.py`, Docker wykona od
nowa tylko ostatnie `COPY`, a wolne `pip install` weźmie z cache.

Pułapka: `RUN apt-get update` jako osobna instrukcja. Jej tekst się nie zmienia, więc Docker bierze z cache
starą listę pakietów. Dlatego pisze się `RUN apt-get update && apt-get install -y ...` w jednej instrukcji.

:::find_bug{id=cache-kolejnosc}
question: "Ten Dockerfile działa, ale po każdej zmianie w kodzie instaluje wszystkie zależności od nowa. Która linia jest winna?"
language: dockerfile
code: |
  FROM python:3.14-slim
  WORKDIR /app
  COPY . .
  RUN pip install --no-cache-dir -r requirements.txt
  CMD ["python", "app.py"]
bug_lines: [3]
fix: |
  COPY requirements.txt .
  RUN pip install --no-cache-dir -r requirements.txt
  COPY . .
why: "`COPY . .` kopiuje cały kod, więc każda zmiana dowolnego pliku unieważnia tę warstwę i wszystkie następne, w tym `pip install`. Po rozdzieleniu instalacja zależności trafia do cache, dopóki nie zmieni się `requirements.txt`."
:::

## Kontekst budowania i .dockerignore
Kropka w `docker build -t app .` to **kontekst budowania** (build context): katalog, z którego `COPY` może brać
pliki. Jeśli leży w nim `.git`, środowisko wirtualne albo pliki z danymi, to:

- budowanie zwalnia, bo pliki trzeba przesłać do budującego,
- `COPY . .` wrzuci je do obrazu, razem z **sekretami** z pliku `.env`,
- cache unieważnia się przy zmianie plików, które nie mają nic wspólnego z aplikacją.

Rozwiązaniem jest plik **`.dockerignore`** w katalogu kontekstu. Działa podobnie do `.gitignore`:

```
.git
.env
.venv/
__pycache__/
*.pyc
```

Pliki pasujące do wzorców nie trafiają do kontekstu, więc żadne `COPY` ich nie skopiuje.

## Budowanie wieloetapowe (multi-stage)
Do zbudowania aplikacji potrzeba często więcej niż do jej uruchomienia: kompilatora, nagłówków, narzędzi.
W obrazie produkcyjnym to zbędne megabajty i zbędna powierzchnia ataku.

**Multi-stage build** to Dockerfile z kilkoma `FROM`. Każde `FROM` zaczyna nowy etap (stage) od czystego obrazu.
Ostatni etap staje się obrazem wynikowym, a z wcześniejszych kopiujesz tylko gotowe pliki przez
`COPY --from=<etap>`.

```dockerfile
FROM golang:1.27-alpine AS build
WORKDIR /src
COPY main.go .
RUN CGO_ENABLED=0 go build -o /out/hello main.go

FROM scratch
COPY --from=build /out/hello /hello
ENTRYPOINT ["/hello"]
```

Pierwszy etap ma cały kompilator Go. Drugi zaczyna od `scratch`, czyli pustego obrazu, i dostaje jeden plik
wykonywalny. Kompilator nie trafia do obrazu końcowego.

W Pythonie wzorzec jest ten sam: w etapie `build` tworzysz środowisko wirtualne i instalujesz zależności
(tam mogą być kompilatory dla pakietów z rozszerzeniami w C), a do etapu końcowego kopiujesz gotowy katalog:

```dockerfile
FROM python:3.14-slim AS build
RUN python -m venv /venv
COPY requirements.txt .
RUN /venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.14-slim
COPY --from=build /venv /venv
ENV PATH="/venv/bin:$PATH"
WORKDIR /app
COPY app.py .
CMD ["python", "app.py"]
```

:::quiz_single{id=multistage}
question: "Co trafia do obrazu wynikowego przy budowaniu wieloetapowym?"
options:
  - {text: "Tylko warstwy ostatniego etapu, w tym pliki skopiowane do niego przez `COPY --from`", correct: true}
  - {text: "Warstwy wszystkich etapów, ułożone jedna na drugiej", correct: false, why: "Wcześniejsze etapy służą tylko do budowania; ich warstwy nie wchodzą do obrazu końcowego."}
  - {text: "Tylko pierwszy etap, pozostałe to testy", correct: false, why: "Jest odwrotnie: obrazem staje się ostatni etap (albo wskazany przez `--target`)."}
:::

## Ćwiczenia w terminalu (na komputerze)
Potrzebujesz Dockera (`docker version` ma pokazać sekcje Client i Server). Rozmiary i czasy mogą się u Ciebie
nieco różnić.

**a) Pliki projektu:**
```bash
mkdir docker-lab && cd docker-lab
```
Utwórz `app.py`:
```python
from flask import Flask

app = Flask(__name__)


@app.get("/")
def index():
    return "Czesc z kontenera!\n"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
```
Utwórz `requirements.txt` z jedną linią `flask==3.1.3` oraz `Dockerfile` o treści z kroku „Dockerfile: przepis na obraz”.

**b) Pierwsze budowanie:**
```bash
docker build -t lab:1 .
```
Log pokazuje kroki `[1/5]` do `[5/5]`; najdłużej trwa `RUN pip install`.

**c) Budowanie bez zmian:**
```bash
docker build -t lab:1 .
```
Kroki 2 do 5 mają dopisek `CACHED`, a całość trwa ułamek sekundy.

**d) Zmiana tylko w kodzie:** zmień w `app.py` tekst na `Czesc, wersja 2!` i zbuduj z nowym tagiem.
```bash
docker build -t lab:2 .
```
`COPY requirements.txt` i `RUN pip install` są `CACHED`. Od nowa wykonał się tylko krok `COPY app.py .`.

**e) Uruchomienie:**
```bash
docker run -d --name web -p 8000:8000 lab:2
```
```bash
curl localhost:8000
```
Wypisze `Czesc, wersja 2!`. Opcja `-d` uruchamia w tle, a `-p 8000:8000` łączy port hosta z portem kontenera.
```bash
docker ps
```
Kolumna `PORTS` pokazuje `0.0.0.0:8000->8000/tcp`.
```bash
docker logs web
```
Zobaczysz log Flaska z Twoim żądaniem `GET /`.

**f) Warstwy obrazu:**
```bash
docker history lab:2
```
Na górze są Twoje instrukcje (`CMD`, `EXPOSE`, `COPY app.py`, `RUN ... pip install`), niżej warstwy obrazu bazowego.
Instrukcje `CMD` i `EXPOSE` mają rozmiar `0B`: zmieniają tylko metadane.

**g) Sprzątanie kontenera:**
```bash
docker rm -f web
```

**h) Multi-stage:** w nowym katalogu `multi-lab` utwórz `main.go`:
```go
package main

import "fmt"

func main() {
	fmt.Println("Czesc z malego obrazu!")
}
```
oraz `Dockerfile` z przykładu w Go z kroku o multi-stage. Zbuduj obraz końcowy i osobno sam pierwszy etap:
```bash
docker build -t hello:multi .
```
```bash
docker build -t hello:build --target build .
```
```bash
docker run --rm hello:multi
```
Wypisze `Czesc z malego obrazu!`.
```bash
docker image ls hello
```
`hello:build` zajmuje kilkaset megabajtów (u mnie 428 MB), a `hello:multi` kilka megabajtów (u mnie 3,78 MB).

**i) Kontekst i `.dockerignore`:** wróć do `docker-lab`, utwórz duży plik i plik z „sekretem”:
```bash
mkdir big && dd if=/dev/zero of=big/duzy.bin bs=1M count=50
```
```bash
echo "HASLO=tajne" > .env
```
Utwórz `Dockerfile.ctx`:
```dockerfile
FROM alpine:3.22
WORKDIR /app
COPY . .
CMD ["ls", "-a"]
```
```bash
docker build -f Dockerfile.ctx -t ctx:1 . && docker run --rm ctx:1
```
W logu budowania jest linia `transferring context` z rozmiarem ponad 50 MB, a lista plików w obrazie zawiera `.env` i `big`.
Teraz dodaj `.dockerignore` z liniami `.env` i `big/` i powtórz:
```bash
docker build -f Dockerfile.ctx -t ctx:2 . && docker run --rm ctx:2
```
Kontekst ma teraz kilkaset bajtów, a `.env` i `big` nie ma w obrazie.

## Sprawdź się

:::order{id=kolejnosc-dockerfile}
question: "Ułóż instrukcje Dockerfile dla aplikacji w Pythonie tak, żeby cache działał najlepiej."
steps:
  - "FROM python:3.14-slim"
  - "WORKDIR /app"
  - "COPY requirements.txt ."
  - "RUN pip install --no-cache-dir -r requirements.txt"
  - "COPY . ."
  - "CMD [\"python\", \"app.py\"]"
explanation: "Zależności zmieniają się rzadziej niż kod, więc ich instalacja jest przed skopiowaniem kodu."
:::

:::quiz_single{id=cache-uniewaznienie}
question: "Dockerfile ma 8 instrukcji. Zmieniasz plik kopiowany przez instrukcję nr 4. Co Docker wykona od nowa?"
options:
  - {text: "Instrukcje od 4 do 8", correct: true}
  - {text: "Tylko instrukcję 4", correct: false, why: "Każda warstwa jest budowana na poprzedniej, więc zmiana warstwy 4 unieważnia wszystkie kolejne."}
  - {text: "Wszystkie 8 instrukcji", correct: false, why: "Instrukcje 1 do 3 nie zmieniły się i zostaną wzięte z cache."}
:::

:::quiz_single{id=cmd-run}
question: "W Dockerfile ktoś napisał `RUN python app.py`, żeby „uruchomić serwer”. Co się stanie?"
options:
  - {text: "Serwer wystartuje podczas `docker build` i budowanie nigdy się nie skończy, bo instrukcja czeka na koniec komendy", correct: true}
  - {text: "Serwer wystartuje przy `docker run`, tak jak z `CMD`", correct: false, why: "`RUN` wykonuje się w czasie budowania. Komendę startową kontenera ustawia `CMD` albo `ENTRYPOINT`."}
  - {text: "Docker zgłosi błąd składni", correct: false, why: "Składnia jest poprawna; błędny jest moment wykonania."}
:::

:::quiz_multi{id=dockerignore}
question: "Co daje plik `.dockerignore`? Zaznacz wszystkie poprawne."
options:
  - {text: "Mniejszy kontekst, więc szybsze budowanie", correct: true}
  - {text: "Ochronę przed przypadkowym skopiowaniem `.env` lub `.git` do obrazu przez `COPY . .`", correct: true}
  - {text: "Rzadsze unieważnianie cache przez pliki niezwiązane z aplikacją", correct: true}
  - {text: "Usunięcie wymienionych plików z katalogu na hoście", correct: false, why: "Plik wpływa tylko na to, co trafia do kontekstu budowania; niczego nie usuwa z dysku."}
:::

:::true_false{id=tag-latest}
statement: "Tag `latest` zawsze wskazuje najnowszą wersję obrazu, więc `FROM python:latest` jest bezpiecznym wyborem na produkcję."
answer: false
why: "`latest` to zwykły tag, domyślny, gdy nie podasz innego. Tagi można przesuwać, więc ten sam Dockerfile jutro zbuduje coś innego. Przypinaj konkretną wersję (np. `python:3.14-slim`), a dla pełnej powtarzalności także digest."
:::

:::cloze{id=exec-form}
text: "Zapis CMD jako tablica JSON to forma {{c1::exec}}: aplikacja startuje bezpośrednio i dostaje PID {{c2::1}}. Zapis zwykłym tekstem to forma shell, w której aplikację uruchamia /bin/sh."
accept:
  c1: ["exec"]
  c2: ["1", "jeden"]
explanation: "W formie shell PID 1 ma `/bin/sh -c ...`, a aplikacja jest jej dzieckiem, więc sygnał z `docker stop` może do niej nie dotrzeć."
:::

:::flashcard{id=fiszka-warstwy}
front: "Czym jest warstwa obrazu i czym różni się od warstwy kontenera?"
back: "Warstwa obrazu: niezmienny zestaw zmian w plikach, powstały z instrukcji Dockerfile; współdzielona między obrazami i kontenerami. Warstwa kontenera: cienka, zapisywalna, osobna dla każdego kontenera; zmiany trafiają do niej przez copy-on-write i giną przy usunięciu kontenera."
:::

:::flashcard{id=fiszka-cache}
front: "Jak działa cache budowania i jaka z tego zasada?"
back: "Docker używa gotowej warstwy, jeśli instrukcja (dla RUN) lub zawartość plików (dla COPY/ADD) się nie zmieniła. Pierwsza zmiana unieważnia tę warstwę i wszystkie następne. Zasada: rzadko zmieniane rzeczy na górze; najpierw plik zależności i instalacja, potem kod."
:::
