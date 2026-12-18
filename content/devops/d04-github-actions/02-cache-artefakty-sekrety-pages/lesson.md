---
id: d04-github-actions.l02
title: "Cache, artefakty, sekrety, macierze i deploy na Pages"
estimated_minutes: 45
objectives:
  - "Przyspieszam pipeline cache'em i rozumiem klucze, restore-keys i zasięg gałęzi"
  - "Przenoszę pliki między jobami artefaktami i wiem, czym różnią się od cache"
  - "Przechowuję sekrety bezpiecznie i znam ich ograniczenia (maskowanie, forki, środowiska)"
  - "Testuję na wielu wersjach macierzą i wdrażam statyczną stronę na GitHub Pages"
sources:
  - title: "GitHub Docs: Dependency caching reference"
    url: "https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching"
    kind: docs
  - title: "GitHub Docs: Running variations of jobs in a workflow (matrix)"
    url: "https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations"
    kind: docs
  - title: "GitHub Docs: Using secrets in GitHub Actions"
    url: "https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets"
    kind: docs
  - title: "GitHub Docs: Using custom workflows with GitHub Pages"
    url: "https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages"
    kind: docs
---
## Cache: nie instaluj wszystkiego od zera
Każdy job startuje na czystej maszynie, więc bez cache przy każdym przebiegu pobierasz te same paczki. Akcja
`actions/cache@v6` zapisuje katalog pod **kluczem** i przywraca go w kolejnych przebiegach:

```yaml
- uses: actions/cache@v6
  with:
    path: ~/.cache/pip
    key: pip-${{ runner.os }}-${{ hashFiles('requirements*.txt') }}
    restore-keys: |
      pip-${{ runner.os }}-
```

- `key` zawiera hash pliku zależności. Zmiana zależności daje nowy klucz, a więc nowy cache.
- Najpierw szukane jest **dokładne** trafienie w `key`. Gdy go nie ma, `restore-keys` szukają po prefiksie
  i biorą **najnowszy** pasujący wpis. Wtedy output `cache-hit` jest `false`, ale część paczek już jest.
- Cache jest **niezmienny**: nie da się nadpisać wpisu pod istniejącym kluczem, tylko utworzyć nowy klucz.
- Limity: domyślnie 10 GB na repozytorium; wpisy nieużywane ponad 7 dni są usuwane.
- Zasięg: przebieg widzi cache ze swojej gałęzi i z gałęzi domyślnej (PR także z gałęzi docelowej), ale nie
  z gałęzi siostrzanych.

Dla Pythona często wystarczy wbudowany cache w `actions/setup-python@v7`: `cache: pip`. Akcja sama szuka
`requirements.txt` albo `pyproject.toml`; inną nazwę pliku podajesz w `cache-dependency-path`.

:::quiz_single{id=restore-keys}
question: "Zmieniłeś requirements.txt. Klucz `pip-Linux-<nowy hash>` nie istnieje, ale jest wpis `pip-Linux-<stary hash>`, a restore-keys to `pip-Linux-`. Co się stanie?"
options:
  - {text: "Przywrócony zostanie stary wpis (cache-hit = false), pip doinstaluje różnice, a na końcu joba powstanie wpis pod nowym kluczem", correct: true}
  - {text: "Cache zostanie pominięty, bo klucz się nie zgadza", correct: false, why: "Właśnie po to są restore-keys: częściowe trafienie po prefiksie zamiast instalacji od zera."}
  - {text: "Stary wpis zostanie nadpisany nową zawartością", correct: false, why: "Wpisy cache są niezmienne; nowa zawartość trafia pod nowy klucz."}
explanation: "cache-hit jest true tylko przy dokładnym trafieniu w key. Częściowe trafienie przyspiesza instalację, a nowy wpis zapisuje się w kroku post po udanym jobie."
:::

## Artefakty: pliki między jobami i dla ludzi
**Artefakt** to plik lub katalog zapisany przez przebieg: raport testów, zbudowana paczka, strona. Służy do dwóch
rzeczy: przeniesienia plików do innego joba i pobrania wyniku przez człowieka (karta przebiegu albo
`gh run download`).

```yaml
- uses: actions/upload-artifact@v7
  with:
    name: raport-testow
    path: raport.xml
    retention-days: 5
```

W innym jobie (z `needs`) pobierasz go przez `actions/download-artifact@v8` z tym samym `name`.

- Domyślnie artefakty i logi są przechowywane **90 dni**; `retention-days` skraca ten czas.
- Od wersji 4 artefakty są niezmienne: drugi upload pod tą samą nazwą w jednym przebiegu to błąd, chyba że
  ustawisz `overwrite: true`.

Cache a artefakt: cache to **optymalizacja** (może go nie być i job ma działać), a artefakt to **wynik**,
na którym inny job lub człowiek polega.

:::match{id=cache-czy-artefakt}
question: "Dopasuj potrzebę do mechanizmu"
pairs:
  - {left: "pobrane paczki pip, żeby następny przebieg był szybszy", right: "cache"}
  - {left: "plik .whl z joba build potrzebny w jobie deploy", right: "artefakt (upload i download)"}
  - {left: "przekazanie krótkiego napisu, np. tagu obrazu, do innego joba", right: "outputs joba"}
  - {left: "hasło do rejestru obrazów", right: "sekret"}
explanation: "Pytanie kontrolne: czy job ma działać, gdy tego nie ma? Jeśli tak, to cache. Jeśli nie, to artefakt albo output. Poufne wartości nigdy nie idą przez cache ani artefakt, bo te może pobrać każdy z dostępem do repozytorium."
:::

## Sekrety, zmienne i środowiska
**Sekrety** (secrets) dodajesz w ustawieniach repozytorium albo `gh secret set NAZWA`. W workflow czytasz je przez
`${{ secrets.NAZWA }}`, najlepiej przekazując do kroku przez `env:`. Zasady:

- GitHub **maskuje** wartości sekretów w logach (`***`). Przekształcona wartość, np. zakodowana w base64, nie musi
  zostać zamaskowana, więc nigdy nie wypisuj sekretów.
- Sekretów **nie da się użyć wprost w `if:`**. Obejście: przypisz sekret do zmiennej `env` joba i sprawdzaj zmienną.
- Workflow z PR z forka nie dostaje sekretów.
- Wartości niejawne, np. nazwę regionu, trzymasz w **zmiennych** (`gh variable set`, kontekst `vars`).

**Środowiska** (environments), np. `staging` i `production`, mają własne sekrety i reguły ochrony, np. wymagane
zatwierdzenie przez wskazane osoby przed startem joba. Job deklaruje `environment: production` i dopiero wtedy
widzi sekrety tego środowiska.

Coraz częściej do chmury nie trzyma się w sekretach stałych kluczy. Job z uprawnieniem `id-token: write` dostaje
od GitHuba token **OIDC** i wymienia go u dostawcy chmury na krótkotrwałe poświadczenia. Nie ma czego ukraść
na stałe.

:::quiz_single{id=sekret-if}
question: "Chcesz uruchomić krok deploy tylko, gdy w repozytorium ustawiono sekret DEPLOY_TOKEN. Co zadziała?"
options:
  - {text: "Ustawić w jobie `env: TOKEN: ${{ secrets.DEPLOY_TOKEN }}` i w kroku `if: env.TOKEN != ''`", correct: true}
  - {text: "`if: secrets.DEPLOY_TOKEN != ''` w kroku", correct: false, why: "Kontekst secrets nie jest dostępny w if; actionlint zgłasza `context \"secrets\" is not allowed here`."}
  - {text: "Nie da się sprawdzić istnienia sekretu w workflow", correct: false, why: "Da się, pośrednio przez zmienną env, tak jak w pierwszej odpowiedzi."}
explanation: "To zalecane w dokumentacji GitHuba obejście. Sam sekret nadal jest zamaskowany w logach."
:::

:::true_false{id=sekret-fork}
statement: "Gdy obca osoba otworzy pull request z forka, workflow uruchomiony zdarzeniem pull_request ma dostęp do sekretów repozytorium, więc może je wypisać."
answer: false
why: "Poza GITHUB_TOKEN sekrety nie są przekazywane do przebiegów uruchomionych z forka. Ryzykowne jest dopiero pull_request_target z kodem z forka."
:::

## Macierz: jedna definicja, wiele jobów
`strategy.matrix` tworzy osobny job dla każdej kombinacji wartości:

```yaml
jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest]
        python: ["3.13", "3.14"]
        exclude:
          - os: windows-latest
            python: "3.13"
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python }}
      - run: python -V
```

Tu 2 × 2 = 4 kombinacje minus 1 wykluczona = **3 joby**, działające równolegle.

- `exclude` usuwa kombinacje. `include` dodaje pola do pasujących kombinacji, a gdy nic nie pasuje, tworzy nową.
- `fail-fast` jest domyślnie `true`: porażka jednego joba anuluje pozostałe z macierzy. W testach na wielu
  wersjach zwykle chcesz `false`, żeby zobaczyć pełny obraz.
- Jedna macierz może wygenerować najwyżej 256 jobów na przebieg.

Wersje w YAML-u wpisuj w cudzysłowie: `3.10` bez cudzysłowu to liczba 3.1.

:::quiz_single{id=ile-jobow}
question: "Macierz: `os: [ubuntu-latest, macos-latest]`, `python: [\"3.12\", \"3.13\", \"3.14\"]`, plus `exclude` z jedną kombinacją (macos-latest, 3.12). Ile jobów powstanie?"
options:
  - {text: "5", correct: true}
  - {text: "6", correct: false, why: "6 to iloczyn kartezjański przed wykluczeniem; exclude usuwa jedną kombinację."}
  - {text: "4", correct: false, why: "exclude usuwa tylko kombinacje, które pasują do wszystkich podanych pól, czyli jedną."}
explanation: "2 × 3 = 6 kombinacji, minus 1 wykluczona."
:::

:::true_false{id=fail-fast}
statement: "Domyślnie, gdy jeden job z macierzy zakończy się błędem, GitHub anuluje pozostałe joby tej macierzy, które jeszcze trwają lub czekają."
answer: true
why: "strategy.fail-fast ma domyślnie wartość true. Ustaw false, gdy chcesz wyniki ze wszystkich kombinacji."
:::

## Deploy na GitHub Pages i concurrency
GitHub Pages hostuje statyczną stronę z repozytorium. Najpierw w **Settings, Pages, Build and deployment,
Source** wybierasz **GitHub Actions**. Potem workflow z dwoma jobami:

```yaml
name: Pages
on:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: pages
  cancel-in-progress: false
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: mkdir -p _site && echo "<h1>Build ${GITHUB_SHA::7}</h1>" > _site/index.html
      - uses: actions/configure-pages@v6
      - uses: actions/upload-pages-artifact@v5
        with:
          path: _site
  deploy:
    needs: build
    runs-on: ubuntu-latest
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v5
```

- `upload-pages-artifact` pakuje katalog (domyślnie `_site/`) w specjalny artefakt.
- Job `deploy` potrzebuje `pages: write` i `id-token: write` oraz środowiska `github-pages`, które GitHub tworzy
  sam przy pierwszym wdrożeniu.
- `concurrency` z jedną grupą sprawia, że dwa wdrożenia nie idą naraz. `cancel-in-progress: false` pozwala
  dokończyć trwające; w workflow z testami PR często daje się `true`, żeby nowy push anulował stary przebieg.

:::quiz_multi{id=pages-wymagania}
question: "Które elementy są potrzebne, żeby job deploy z actions/deploy-pages zadziałał? Zaznacz wszystkie."
options:
  - {text: "Uprawnienia `pages: write` i `id-token: write`", correct: true}
  - {text: "Artefakt Pages z joba build i `needs: build`", correct: true}
  - {text: "Źródło Pages ustawione na GitHub Actions w ustawieniach repozytorium", correct: true}
  - {text: "Sekret z osobistym tokenem dostępu (PAT)", correct: false, why: "Wdrożenie używa tokenu OIDC i GITHUB_TOKEN z uprawnieniami z sekcji permissions; PAT nie jest potrzebny."}
  - {text: "Gałąź gh-pages w repozytorium", correct: false, why: "Gałąź gh-pages to stary sposób publikacji z gałęzi. Przy źródle GitHub Actions strona pochodzi z artefaktu."}
explanation: "Bez needs job deploy ruszyłby równolegle i czekałby na artefakt, którego jeszcze nie ma."
:::

## Ćwiczenia w terminalu (na komputerze)
Kontynuujesz repozytorium `ci-lab` z lekcji 1.

**a) Cache i macierz:** w `ci.yml` w jobie `test` dodaj macierz `python: ["3.13", "3.14"]` z `fail-fast: false`,
w kroku setup-python ustaw `python-version: ${{ matrix.python }}`, `cache: pip` i
`cache-dependency-path: requirements-dev.txt`. Wypchnij zmiany.
```bash
gh run watch
```
Zamiast jednego joba zobaczysz dwa: `test (3.13)` i `test (3.14)`.
```bash
gh cache list
```
Pojawią się wpisy z kluczem zaczynającym się od `setup-python-`. Uruchom workflow drugi raz
(`gh workflow run ci.yml`): w logu kroku setup-python zobaczysz informację o przywróceniu cache.

**b) Artefakt:** dodaj w jobie `test` raport i jego upload:
```yaml
      - run: python -m pytest -q --junitxml=raport-${{ matrix.python }}.xml
      - if: always()
        uses: actions/upload-artifact@v7
        with:
          name: raport-${{ matrix.python }}
          path: raport-${{ matrix.python }}.xml
```
Nazwa zawiera wersję, bo dwa joby macierzy nie mogą wysłać artefaktu o tej samej nazwie. Po przebiegu:
```bash
gh run download -n raport-3.14
```
W katalogu pojawi się `raport-3.14.xml` z wynikiem pytest w formacie JUnit XML.

**c) Sekret i maskowanie:**
```bash
gh secret set DEMO_SEKRET --body "to-jest-tajne"
```
Dodaj krok `- run: echo "sekret to $S"` z `env: { S: "${{ secrets.DEMO_SEKRET }}" }`. W logu zobaczysz
`sekret to ***`. Usuń ten krok po ćwiczeniu.

**d) Strona na Pages:** w Settings, Pages ustaw Source na GitHub Actions. Dodaj `.github/workflows/pages.yml`
z kroku o Pages i wypchnij.
```bash
gh run watch
```
Po zakończeniu job `deploy` pokazuje adres `https://<twoj-login>.github.io/ci-lab/`, a strona wyświetla
`Build` i skrót SHA ostatniego commita.

## Sprawdź się

:::quiz_single{id=concurrency-pr}
question: "Na gałęzi PR robisz trzy pushe w minutę. Każdy uruchamia 10-minutowe testy. Jaki zapis sprawi, że liczy się tylko najnowszy?"
options:
  - {text: "`concurrency: { group: ${{ github.workflow }}-${{ github.ref }}, cancel-in-progress: true }`", correct: true}
  - {text: "`timeout-minutes: 1`", correct: false, why: "Timeout przerwałby każdy przebieg po minucie, także ten najnowszy."}
  - {text: "`strategy: { fail-fast: true }`", correct: false, why: "fail-fast działa w obrębie jednej macierzy, nie między przebiegami."}
explanation: "Grupa z nazwą gałęzi sprawia, że przebiegi tej samej gałęzi wykluczają się nawzajem, a cancel-in-progress anuluje starszy."
:::

:::cloze{id=cache-dni}
text: "Wpis cache GitHub Actions nieużywany przez ponad {{c1::7}} dni jest usuwany, a domyślny limit cache na repozytorium to {{c2::10}} GB."
accept:
  c1: ["7", "siedem"]
  c2: ["10", "dziesięć"]
explanation: "Gdy repozytorium przekroczy limit, najpierw usuwane są wpisy najdawniej używane."
:::

:::flashcard{id=fiszka-cache-artefakt}
front: "Cache a artefakt w GitHub Actions"
back: "Cache: optymalizacja (np. paczki pip), klucz z hashem pliku zależności, restore-keys po prefiksie, wpisy niezmienne, 10 GB na repo, usuwane po 7 dniach bez użycia. Artefakt: wynik przebiegu (paczka, raport, strona) przenoszony między jobami lub pobierany przez człowieka; domyślnie 90 dni."
:::

:::flashcard{id=fiszka-pages}
front: "Minimalny przepis na deploy GitHub Pages z Actions"
back: "Source w ustawieniach Pages: GitHub Actions. Job build: checkout, zbudowanie katalogu, upload-pages-artifact. Job deploy: needs build, permissions pages: write i id-token: write, environment github-pages, deploy-pages. Do tego concurrency, żeby wdrożenia nie szły równolegle."
:::
