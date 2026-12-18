# 4. Format treści („content as code”)

Treść żyje w osobnym katalogu `content/` (w tym samym repo albo osobnym, decyzja w [ADR-0002](adr/0002-content-as-code.md)).
Pisze się ją ręcznie albo generuje LLM-em (np. Claude w tym repo, Ollama lokalnie), a **walidator odrzuca
wszystko, co nie spełnia schematu**, zanim trafi do bazy.

## 4.1 Struktura katalogów

```
content/
  tracks.yaml                       # lista ścieżek i kolejność
  python/                           # ścieżka
    track.yaml
    py-basics/                      # moduł
      module.yaml
      01-zmienne-i-typy/            # lekcja
        lesson.md                   # teoria w krokach + wplecione ćwiczenia (bloki :::)
        quiz.yaml                   # sprawdzian lekcji (opcjonalny, gdy ćwiczenia są w lesson.md)
        cards.yaml                  # fiszki ręczne (dodatkowe do automatycznych)
        tasks/
          suma-cyfr/                # zadanie z kodem
            task.yaml
            starter.py
            tests_public.py
            tests_hidden.py
            solution.py
  devops/
    linux-files/
      module.yaml
      02-uprawnienia/
        lesson.md
        tasks/
          chmod-deploy/             # zadanie DevOps (lab)
            task.yaml
            setup.sh                # przygotowanie środowiska
            check.py                # weryfikacja stanu końcowego
            solution.md
  projects/
    cicd-pipeline/project.yaml      # projekt portfolio: kryteria i checklista
  roadmap-map.yaml                  # mapowanie tematów roadmap.sh → moduły
schemas/                            # JSON Schema generowane z modeli Pydantic
```

Zasady nazw: katalogi `kebab-case` z numerem kolejności dla lekcji; `id` elementów są **globalne i stałe**:
`<moduł>.<lekcja>.<lokalny-id>`, np. `linux-files.l02.q-sticky`.

## 4.2 Schematy plików

### `module.yaml`
```yaml
id: linux-files                    # wymagane, unikalne, [a-z0-9-]
title: "Linux: pliki, uprawnienia, użytkownicy"
track: devops
order: 2
prerequisites: [linux-processes]   # graf zależności; walidator sprawdza brak cykli
roadmap_refs:                      # tematy z roadmap.sh (id węzłów), patrz 4.6
  - linux/file-permissions@TnrT-cqMA8urew9nLv0Ns
  - linux/inodes@AwQJYL60NNbA5_z7iLcM7
estimated_hours: 4
mastery_weights: {cards: 0.4, quizzes: 0.2, practice: 0.4}
unlock: {pass_quiz: 0.8}           # warunek odblokowania następnych modułów
interview_tags: [linux, troubleshooting]
```

### `lesson.md`
Frontmatter YAML + Markdown. Każdy nagłówek `##` to **krok** (3–5 min teorii). Ćwiczenia wplata się blokami
`:::typ{id=...}` bezpośrednio po kroku, którego dotyczą.

```yaml
---
id: linux-files.l02
title: "Uprawnienia rwx"
estimated_minutes: 60
objectives:
  - "Czytam i zapisuję uprawnienia w zapisie literowym i liczbowym"
  - "Wiem, od czego zależy skasowanie pliku"
---
```

### Typy elementów (wspólne pola: `id`, `type`, `explanation`, `difficulty`, `tags`, `mobile`)

| `type` | Pola specyficzne | Sprawdzanie | Na telefon |
|---|---|---|---|
| `quiz_single` / `quiz_multi` | `question`, `options[]` (`text`, `correct`, `why`) | dokładne | tak |
| `true_false` | `statement`, `answer`, `why` | dokładne | tak |
| `cloze` | `text` z lukami `{{c1::odpowiedź}}`, `accept` (warianty, regex) | normalizacja + warianty | tak |
| `match` | `pairs[]` (`left`, `right`) | każda para | tak |
| `order` | `steps[]` w dobrej kolejności | porównanie listy | tak |
| `find_bug` | `language`, `code`, `bug_lines[]`, `fix`, `why` | wskazanie linii + opcjonalnie poprawka | tak (bez poprawki) |
| `command` („co robi ta komenda”) | `command`, `options[]` | jak quiz | tak |
| `open` | `question`, `reference_answer`, `rubric[]` | LLM wg rubryki, fallback: samoocena | nie |
| `flashcard` | `front`, `back` | samoocena FSRS | tak |
| `code_python` | katalog zadania | sandbox + testy | nie |
| `sql` | `schema.sql`, `seed.sql`, `expected.sql`, `order_matters` | porównanie wyników | nie |
| `devops_lab` | katalog zadania (`setup.sh`, `check.py`) | stan końcowy w VM | nie |
| `breakfix` | `break.sh`, `check.py`, `symptoms` | stan końcowy + krótki „postmortem” (`open`) | nie |
| `system_design` | `prompt`, `requirements[]`, `reference.md`, `rubric[]` | rubryka + LLM | nie |

### `task.yaml` (zadanie z kodem)
```yaml
id: py-basics.l01.suma-cyfr
type: code_python
title: "Suma cyfr"
difficulty: 1
pattern: math              # dla algorytmów: two_pointers, sliding_window, bfs, ...
entrypoint: suma_cyfr      # funkcja w starter.py
limits: {time_s: 2, memory_mb: 128}
complexity: {time: "O(d)", check: none}   # none | empirical (patrz 05-gradery)
hints:
  - "Ostatnią cyfrę liczby daje reszta z dzielenia przez 10."
  - "Po odczytaniu ostatniej cyfry usuń ją dzieleniem całkowitym."
  - "Pętla while n > 0: suma += n % 10; n //= 10. Pamiętaj o liczbach ujemnych."
reveal_solution: after_pass_or_give_up
spaced_practice: [3, 7]    # dni do powtórnego zadania
```

### `task.yaml` (zadanie DevOps)
```yaml
id: linux-files.l02.chmod-deploy
type: devops_lab
title: "Napraw uprawnienia katalogu wdrożenia"
environment: {profile: linux-basic, snapshot: clean, timeout_min: 30, network: none}
instructions: |
  Użytkownik `deploy` musi móc zapisywać w `/srv/app`, grupa `devs` tylko czytać,
  reszta nie ma dostępu. Klucz `/home/deploy/.ssh/id_ed25519` ma mieć bezpieczne prawa.
checks: check.py           # zwraca JSON: lista {name, passed, message}
hints: ["Kto jest właścicielem /srv/app? Sprawdź ls -ld.", "chown deploy:devs ...", "chmod 750 /srv/app; chmod 600 klucz"]
```

### `project.yaml` (projekt portfolio)
```yaml
id: proj-cicd-pipeline
title: "Pełny pipeline CI/CD dla aplikacji Python"
months: [5, 6]
repo_required: true
done_criteria:
  - {id: tests, text: "pytest + coverage ≥ 80% w CI", check: github_actions_status}
  - {id: image, text: "obraz Dockera budowany i skanowany (trivy) w CI", check: manual}
  - {id: deploy, text: "wdrożenie na k3d z Helm po merge do main", check: manual}
quality_checklist: ["README z diagramem", "pre-commit (ruff, mypy)", "brak sekretów w repo (gitleaks)"]
```

## 4.3 Walidator (`learn content validate`)

Modele Pydantic v2 są jedynym źródłem schematu. Z nich generuje się JSON Schema (`schemas/`, podpowiedzi w IDE
przez `# yaml-language-server: $schema=...`) i typy TypeScript dla frontendu.

Walidator **odrzuca** (błąd = exit code 1, import się nie wykonuje):
1. błąd składni YAML/frontmattera albo pole niezgodne ze schematem;
2. duplikat `id` w całej treści; `id` niezgodne ze ścieżką katalogu;
3. nieistniejący prerekwizyt albo **cykl w grafie zależności** (sortowanie topologiczne);
4. quiz bez dokładnie jednej poprawnej odpowiedzi (`quiz_single`) lub bez żadnej (`quiz_multi`);
5. `cloze` bez luki; `match` z powtórzonymi stronami; `order` z mniej niż 3 krokami;
6. zadanie z kodem, którego `solution.py` **nie przechodzi** `tests_public.py` i `tests_hidden.py` w sandboxie,
   albo `starter.py`, który je przechodzi (zadanie byłoby rozwiązane z góry);
7. zadanie DevOps bez `check.py` albo z `check.py`, który na czystym środowisku po `setup.sh` zwraca „zaliczone”;
8. `open` / `system_design` bez `reference_answer` i rubryki z sumą punktów > 0;
9. odwołanie do nieistniejącego `roadmap_refs`;
10. lekcja bez celów (`objectives`) albo z krokiem dłuższym niż ok. 600 słów (ostrzeżenie).

**Ostrzega** (import się wykona): zmieniony `content_hash` przy tym samym `id` (pytanie, czy postęp ma się
zresetować), brak `explanation`, element bez tagów, moduł bez ćwiczeń mobilnych.

Uruchamiany w pre-commit i w CI na każdym PR do treści; `learn content import` wywołuje go zawsze jako pierwszy krok.

## 4.4 Automatyczne fiszki i pytania do powtórek

Po ukończeniu lekcji `srs` tworzy karty z:
- każdego elementu z `mobile: true` (quizy, cloze, match, order, command, find_bug);
- bloków `:::flashcard` w lekcji i pliku `cards.yaml`;
- **definicji** w tekście zapisanych jako `**Termin**: wyjaśnienie` w liście „Do zapamiętania” (parser tworzy
  fiszkę termin → wyjaśnienie);
- opcjonalnie: lokalny LLM proponuje 3–5 dodatkowych fiszek, ale trafiają one do **kolejki do akceptacji**,
  a nie prosto do powtórek (ochrona przed halucynacjami).

## 4.5 Przykładowa kompletna lekcja

Plik `content/devops/linux-files/02-uprawnienia/lesson.md`:

````markdown
---
id: linux-files.l02
title: "Uprawnienia rwx"
estimated_minutes: 60
objectives:
  - "Czytam i zapisuję uprawnienia literowo i liczbowo"
  - "Wiem, od czego zależy skasowanie pliku"
  - "Naprawiam uprawnienia katalogu i klucza SSH"
---

## Trzy prawa dla trzech grup

Każdy plik ma właściciela (user), grupę (group) i resztę świata (others). Dla każdej z nich
są trzy prawa: `r` (czytanie), `w` (zapis), `x` (wykonanie).

Do zapamiętania:
- **r = 4, w = 2, x = 1**: zapis liczbowy to suma praw osobno dla user, group, others.
- **755**: `rwxr-xr-x`, typowo dla katalogów i skryptów.

:::quiz_single{id=q-640}
question: "Plik ma `-rw-r-----`. Jaki to zapis liczbowy?"
options:
  - {text: "640", correct: true, why: "rw-=6, r--=4, ---=0"}
  - {text: "644", correct: false, why: "others nie mają tu r"}
  - {text: "760", correct: false, why: "właściciel nie ma x"}
explanation: "Sumujesz r=4, w=2, x=1 osobno dla każdej trójki."
mobile: true
:::

## Uprawnienia katalogu

Dla katalogu `w` pozwala tworzyć i **usuwać** pliki w środku, a `x` pozwala do niego wejść.
O skasowaniu pliku decyduje więc prawo do katalogu, nie do pliku.

:::true_false{id=tf-delete}
statement: "Pliku z uprawnieniami 444 nie da się skasować bez sudo."
answer: false
why: "Wystarczy prawo w i x do katalogu, w którym leży plik."
mobile: true
:::

:::flashcard{id=fc-dir-x}
front: "Co daje prawo x na katalogu?"
back: "Wejście do katalogu (cd) i dostęp do plików w środku."
:::

## Bezpieczne prawa kluczy

SSH odmówi użycia klucza prywatnego z prawami szerszymi niż `600`.

:::find_bug{id=fb-ssh}
language: bash
code: |
  mkdir -p ~/.ssh
  cp id_ed25519 ~/.ssh/
  chmod 644 ~/.ssh/id_ed25519
  ssh -i ~/.ssh/id_ed25519 deploy@srv
bug_lines: [3]
fix: "chmod 600 ~/.ssh/id_ed25519"
why: "644 pozwala czytać klucz innym, więc SSH go odrzuci (UNPROTECTED PRIVATE KEY FILE)."
mobile: true
:::

:::open{id=open-why-sudo-group}
question: "Dlaczego dodanie użytkownika do grupy docker jest ryzykowne? Odpowiedz w 2–3 zdaniach."
reference_answer: "Członek grupy docker może uruchomić kontener z zamontowanym / hosta i jako root w kontenerze zmienić dowolny plik, więc w praktyce ma roota."
rubric:
  - {id: mount, points: 2, criterion: "Wspomina montowanie systemu plików hosta do kontenera"}
  - {id: root, points: 2, criterion: "Wniosek: to równoważne uprawnieniom roota"}
  - {id: precise, points: 1, criterion: "Brak błędów merytorycznych"}
:::

## Praktyka

:::task{ref=tasks/suma-cyfr}
:::

:::task{ref=tasks/chmod-deploy}
:::
````

`tasks/suma-cyfr/` (Python):

```python
# starter.py
def suma_cyfr(n: int) -> int:
    """Zwróć sumę cyfr liczby całkowitej n (dla ujemnych: sumę cyfr |n|)."""
    raise NotImplementedError

# tests_public.py
from starter import suma_cyfr
def test_przyklady():
    assert suma_cyfr(123) == 6
    assert suma_cyfr(0) == 0

# tests_hidden.py
from starter import suma_cyfr
def test_ujemne():
    assert suma_cyfr(-905) == 14
def test_duza():
    assert suma_cyfr(10**18) == 1

# solution.py
def suma_cyfr(n: int) -> int:
    n, s = abs(n), 0
    while n:
        s += n % 10
        n //= 10
    return s
```

`tasks/chmod-deploy/` (DevOps):

```bash
# setup.sh (uruchamiany jako root w VM po przywróceniu snapshotu "clean")
useradd -m deploy && groupadd -f devs
mkdir -p /srv/app && chmod 777 /srv/app && chown root:root /srv/app
install -d -o deploy -m 700 /home/deploy/.ssh
ssh-keygen -q -t ed25519 -N "" -f /home/deploy/.ssh/id_ed25519
chmod 644 /home/deploy/.ssh/id_ed25519
```

```python
# check.py (uruchamiany przez lab-agent w VM; wypisuje JSON)
import json, os, pwd, grp, stat
def mode(p): return stat.S_IMODE(os.stat(p).st_mode)
st = os.stat("/srv/app")
checks = [
    {"name": "właściciel /srv/app to deploy", "passed": pwd.getpwuid(st.st_uid).pw_name == "deploy"},
    {"name": "grupa /srv/app to devs", "passed": grp.getgrgid(st.st_gid).gr_name == "devs"},
    {"name": "/srv/app ma 750", "passed": mode("/srv/app") == 0o750},
    {"name": "klucz ma 600", "passed": mode("/home/deploy/.ssh/id_ed25519") == 0o600},
]
print(json.dumps({"checks": checks}))
```

## 4.6 Import i aktualizacja struktury z roadmap.sh

Źródło: repozytorium `kamranahmedse/developer-roadmap` (open source). Opisy tematów są w
`src/data/roadmaps/<mapa>/content/<temat>@<id>.md` lub `roadmaps/<mapa>/content/...` (ścieżka zmieniała się
w historii repo), a struktura mapy w pliku `<mapa>.json` (węzły i krawędzie).

`learn roadmap sync --maps devops,linux,docker,kubernetes,aws,python`:
1. `git clone --depth 1 --filter=blob:none --sparse` + `sparse-checkout` tylko wybranych map (kilka MB zamiast całości);
2. parser zamienia JSON mapy na drzewo `ROADMAP_TOPIC` (id węzła, tytuł, rodzic, kolejność) i dołącza opis z `.md`;
3. **diff z poprzednim importem**: nowe, usunięte, zmienione tematy → raport w UI i w `content/roadmap-diff.md`;
4. `roadmap-map.yaml` + pola `roadmap_refs` w modułach mapują tematy na moduły; tematy bez modułu są widoczne
   jako „niepokryte” (to liczy % pokrycia), a moduły odwołujące się do usuniętych tematów dostają ostrzeżenie;
5. opcjonalnie generuje **szkielety** modułów dla niepokrytych tematów (`module.yaml` + pusty `lesson.md`
   z listą pojęć z opisu roadmap.sh), do uzupełnienia ręcznie lub przez LLM.

Format wewnętrzny roadmap.sh nie jest stabilnym API, więc parser ma testy na zapisanym przykładzie
(fixture) i w razie zmiany formatu kończy się czytelnym błędem, a nie cichym zepsuciem mapowania.
Licencja treści roadmap.sh: do użytku prywatnego wystarczy; nie publikujemy ich opisów w publicznym repo
(do repo trafia tylko mapowanie id → moduł).
