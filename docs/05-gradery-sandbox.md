# 5. Gradery i sandbox

## 5.1 Wspólny interfejs pluginów

Każdy typ zadania to plugin w `backend/learn/grading/plugins/<nazwa>/`. Rdzeń zna tylko interfejs; nowy typ =
nowy katalog + wpis w `entry_points`, bez zmian w rdzeniu.

```python
class Grader(Protocol):
    name: str                     # "code_python"
    version: str                  # zapisywane w ATTEMPT.grader
    item_types: set[str]          # {"code_python"}
    runs_in: Literal["inline", "worker"]   # quizy inline w API, reszta w workerze

    def validate_item(self, item: ItemSpec) -> list[ValidationError]: ...   # używa walidator treści
    def prepare(self, item: ItemSpec, attempt: AttemptCtx) -> Prepared: ...  # np. start labu
    def grade(self, item: ItemSpec, submission: Submission, ctx: GradeCtx) -> GradeResult: ...
    def cleanup(self, prepared: Prepared) -> None: ...

@dataclass
class GradeResult:
    result: Literal["pass", "fail", "partial", "error", "timeout"]
    score: float                  # 0..1
    checks: list[Check]           # nazwa, passed, message (dla czytelnego feedbacku)
    feedback_md: str              # tekst dla użytkownika
    artifacts: dict               # stdout/stderr (przycięte), czasy, pomiar złożoności
```

Rejestr pluginów:
| Plugin | Typy | Gdzie działa |
|---|---|---|
| `quiz` | quiz_single, quiz_multi, true_false, cloze, match, order, command, find_bug | inline (API) i w PWA offline |
| `code_python` | code_python | worker → sandbox gVisor |
| `sql` | sql | worker → sandbox z PostgreSQL efemerycznym |
| `devops_lab` | devops_lab, breakfix | worker → VM labowa (Incus) |
| `llm_rubric` | open, system_design, postmortem breakfixu | worker → Ollama |
| `interview` | rozmowa techniczna, system design, behawioralna | API (WebSocket) + worker → Ollama |
| `github_check` | kryteria projektów portfolio | worker → GitHub API (opcjonalnie, publiczne repo) |

## 5.2 Wybór izolacji: porównanie

Zagrożenie realistyczne: nie złośliwy napastnik, tylko **Twój własny błąd** (nieskończona pętla, `rm -rf`,
fork bomb, kod wygenerowany przez LLM) oraz zadania DevOps, które z natury wymagają uprawnień roota.

| Opcja | Izolacja | Złożoność | Wydajność | Do czego się nadaje |
|---|---|---|---|---|
| Docker (runc) + seccomp + cap-drop + rootless | średnia (wspólne jądro) | niska | najlepsza | ok dla kodu, nie dla zadań z rootem |
| **Docker + gVisor (runsc)** | **wysoka** (jądro w przestrzeni użytkownika przechwytuje syscalle) | **niska** (zmiana `--runtime`) | narzut na syscalle; dla Pythona akceptowalny | **kod Python/SQL** ✅ |
| nsjail | wysoka (namespaces + seccomp-bpf, precyzyjne limity) | średnia (konfiguracja protobuf) | bardzo dobra | dobra alternatywa dla kodu; mniej przydatna wiedza do pracy |
| Firecracker (microVM) | bardzo wysoka (osobne jądro) | **wysoka** (własne obrazy, sieć TAP, orkiestracja) | start ok. 125 ms | przerost dla 1 użytkownika |
| Judge0 | zależy od `isolate` | średnia, ale osobny stos usług | dobra | wiele języków; mniej elastyczny, znane podatności w przeszłości |
| **Incus VM (KVM)** | **bardzo wysoka** (pełna VM) | niska–średnia | start kilka–kilkanaście s, snapshot w sekundach | **laby DevOps, K8s, breakfix** ✅ |

Decyzja: **dwa poziomy** ([ADR-0003](adr/0003-sandbox.md)):
1. **Kod (Python, SQL):** krótkotrwały kontener `docker run --runtime=runsc` na każde uruchomienie.
2. **DevOps:** jedna VM labowa Incus z profilem, przywracana ze snapshotu przed każdym zadaniem.
   W niej wolno wszystko (root, Docker, k3d), bo host jest oddzielony hiperwizorem.

## 5.3 Sandbox kodu: konfiguracja

```bash
docker run --rm --runtime=runsc \
  --network none --read-only --tmpfs /tmp:rw,size=16m,noexec \
  --memory 256m --memory-swap 256m --cpus 1 --pids-limit 64 \
  --cap-drop ALL --security-opt no-new-privileges --user 65534:65534 \
  -v /var/lib/learn/runs/<attempt_id>:/work:ro \
  learn/python-runner:3.12 python -m runner /work
```

- Obraz `learn/python-runner`: Python 3.12 + pytest + `runner` (harness). Bez kompilatorów i narzędzi sieciowych.
- Kod użytkownika i testy montowane **tylko do odczytu**; wynik wypisywany jako JSON na stdout (limit 256 KB).
- **Testy ukryte** nie trafiają do przeglądarki ani do CLI. Feedback z nich: nazwa testu + wejście dopiero po
  zaliczeniu albo po 3 nieudanych próbach (żeby nie zgadywać pod testy).
- Timeout: `limits.time_s` na test (domyślnie 2 s, `signal.alarm` w harnessie) + twardy limit całego
  kontenera 30 s (`timeout` po stronie workera, potem `docker kill`).
- Sprzątanie: `--rm`, katalog `runs/<attempt_id>` usuwany przez worker; cron co godzinę usuwa osierocone.
- Pula ciepłych kontenerów: niepotrzebna na start (cold start gVisor ok. 0,5–1 s). Do dodania przy potrzebie.

**Pomiar złożoności** (`complexity.check: empirical`): harness uruchamia funkcję na rosnących wejściach
(np. n = 1k, 2k, 4k, 8k, 16k) z generatora w `tests_hidden.py`, mierzy medianę czasu z 5 powtórzeń i dopasowuje
krzywą (1, log n, n, n log n, n²) metodą najmniejszych kwadratów na skali log-log. Wynik to **ostrzeżenie**,
nie zaliczenie/niezaliczenie („Wygląda na O(n²), oczekiwane O(n)”), bo gVisor i szum pomiaru mogą zafałszować
małe różnice. Tam, gdzie się da, test ukryty z dużym wejściem i limitem czasu wymusza złożoność twardo.

**SQL:** kontener `postgres:16-alpine` (gVisor, bez sieci) z `schema.sql` i `seed.sql`; uruchamia zapytanie
użytkownika i `expected.sql`, porównuje wyniki (zbiory wierszy albo listy, gdy `order_matters`), limit
`statement_timeout = 2s`. Feedback: brakujące i nadmiarowe wiersze (pierwsze 10).

## 5.4 Sekwencja: zadanie z kodem

```mermaid
sequenceDiagram
  participant UI as Web UI
  participant API
  participant Q as Redis/Celery
  participant W as Worker
  participant S as Sandbox (gVisor)
  UI->>API: POST /api/attempts {item_id, code}
  API->>API: zapis ATTEMPT(status=queued)
  API->>Q: grade.delay(attempt_id)
  API-->>UI: 202 {attempt_id}
  UI->>API: WS /ws/attempts/{id} (subskrypcja)
  Q->>W: zadanie
  W->>S: docker run --runtime=runsc ... (timeout 30 s)
  alt zakończone
    S-->>W: JSON {tests, times, complexity}
    W->>API: zapis wyniku (pass/fail/partial)
  else timeout / OOM / crash
    W->>S: docker kill
    W->>API: result=timeout|error + opis
  end
  API-->>UI: WS: wynik, checks, następna podpowiedź dostępna
  API->>API: learning: aktualizacja mastery, planowanie powtórki zadania
```

## 5.5 Sekwencja: lab DevOps i `learn check`

```mermaid
sequenceDiagram
  participant U as Dawid (UI lub terminal)
  participant API
  participant W as Worker
  participant VM as VM labowa (Incus)
  participant A as lab-agent (w VM)
  U->>API: POST /api/labs {item_id}
  API->>W: start_lab
  W->>VM: incus restore lab-vm clean (snapshot)
  W->>VM: incus start lab-vm
  W->>A: setup.sh (jako root, timeout 120 s)
  A-->>W: ok
  W-->>API: LAB_ENV ready (expires_at = teraz + timeout_min)
  API-->>U: terminal gotowy (xterm.js ↔ WS ↔ incus exec bash -l)
  Note over U,VM: Dawid pracuje w terminalu przeglądarki albo przez `learn shell` / ssh
  U->>API: learn check  (albo przycisk „Sprawdź”)
  API->>W: check_lab
  W->>A: check.py (timeout 60 s, jako root)
  A-->>W: {"checks":[...]}
  W-->>API: wynik + feedback per check
  API-->>U: ✅/❌ per check, podpowiedź
  Note over W,VM: po zaliczeniu, poddaniu się albo po expires_at
  W->>VM: incus stop + restore clean
```

`lab-agent` to mały proces w VM (Python, socket UNIX udostępniony przez `incus exec`, bez portów sieciowych).
Profile VM (`linux-basic`, `docker`, `k8s`, `aws-local`) różnią się zainstalowanym oprogramowaniem i RAM;
każdy ma snapshot `clean` budowany skryptem (`learn lab build <profil>`) z obrazu `images:ubuntu/24.04`.

**Sieć w labach:** domyślnie `network: none` (brak wyjścia do internetu). Zadania, które muszą pobrać obrazy
(Docker, Helm), korzystają z lokalnego **rejestru-cache** (`registry:2` jako pull-through cache) i lokalnego
proxy pakietów (`apt-cacher-ng`, pip przez `devpi`), dostępnych tylko z sieci labowej. Pełny internet to
świadoma flaga `network: internet` w zadaniu, wyświetlana w UI.

**Break-fix (w stylu SadServers):** jak lab, ale po `setup.sh` uruchamia się `break.sh` (np. zapełniony dysk,
zły wpis w `/etc/hosts`, Pod w CrashLoopBackOff, Nginx z błędną konfiguracją, wyciek pamięci). Zadanie ma
`symptoms` (to, co widzi użytkownik), `check.py` i obowiązkowy krótki **postmortem** (pole `open` oceniane
rubryką: przyczyna, jak znalezione, jak zapobiec). Czas rozwiązania jest zapisywany: na rozmowach SRE liczy się tempo.

**Zadania wymagające prawdziwego AWS** mają `environment.cloud: aws_free_tier` i w UI:
- ⚠️ ostrzeżenie o możliwych kosztach, link do budżetu AWS i obowiązek ustawienia **AWS Budgets** z alertem 1 USD;
- tylko przez Terraform, z tagiem `learn-platform=<attempt_id>` na każdym zasobie;
- po zadaniu (i co godzinę awaryjnie) `terraform destroy` + skrypt `aws-nuke` ograniczony do tagu;
- dostępne dopiero, gdy ta sama rzecz została zaliczona na LocalStack.

## 5.6 Timeouty i błędy

| Sytuacja | Limit | Co widzi użytkownik | Co robi system |
|---|---|---|---|
| Test przekroczył czas | `time_s` (domyślnie 2 s) | „Test X: przekroczony czas (pętla nieskończona albo za wolny algorytm)” | wynik `timeout` dla testu |
| Kontener przekroczył 30 s | 30 s | „Przerwano po 30 s” | `docker kill`, `result=timeout` |
| Brak pamięci | 256 MB | „Za dużo pamięci (OOM)” | wykrycie po kodzie 137 |
| Błąd składni / import | – | traceback z numerem linii (bez ścieżek hosta) | `result=error`, nie liczy się jako próba merytoryczna |
| `setup.sh` labu się wywrócił | 120 s | „Środowisko nie wystartowało, spróbuj ponownie” | log do Lokiego, `LAB_ENV=failed`, restore snapshotu |
| VM nie odpowiada | 60 s na check | „Lab nie odpowiada” | restart VM; po 2 porażkach komunikat z instrukcją `learn lab doctor` |
| Lab porzucony | `timeout_min` | – | automatyczne zatrzymanie i restore |
| Ollama niedostępna / brak VRAM | 90 s | „Ocena AI niedostępna, oceń się sam według rubryki” | fallback (patrz [06-llm.md](06-llm.md)) |
| Kolejka zablokowana | – | status „w kolejce” dłużej niż 60 s | alert w Grafanie (profil `obs`) |

Ponawianie: zadania Celery są idempotentne po `attempt_id`; `acks_late=True`, maks. 2 ponowienia tylko dla
błędów infrastruktury (nie dla `fail`).

## 5.7 Podpowiedzi i rozwiązania

- `hints[0..2]` odblokowują się po kolei: hint 1 od razu na żądanie, hint 2 po pierwszej nieudanej próbie
  albo 5 min pracy, hint 3 po drugiej.
- Rozwiązanie wzorcowe: po zaliczeniu albo po „Poddaję się” (zapisywane jako `gave_up`, obniża mastery).
- Opcjonalnie podpowiedź z LLM (model mały, patrz [06-llm.md](06-llm.md)) dostaje kod użytkownika i wynik testów
  i ma zakaz podawania gotowego kodu; liczona jak hint 2.

## 5.8 System design i rozmowy

- **System design:** odpowiedź = Markdown + diagram Mermaid (podgląd na żywo). Ocena w 3 warstwach:
  (1) checklista wymagań z `requirements[]` (samoocena + LLM wskazuje, czy element występuje w tekście),
  (2) rubryka (skalowanie, dane, niezawodność, SLO/SLI, koszty, kompromisy) oceniana przez LLM,
  (3) porównanie z `reference.md` (LLM wypisuje 3 największe różnice). Szczegóły w [06-llm.md](06-llm.md).
- **Symulacja rozmowy:** sesja na WebSockecie; LLM w roli rekrutera prowadzi według scenariusza z treści
  (pytania startowe, dopytania, czas). Na koniec ocena rubryką rozmowy i lista rzeczy do poprawy.
  Rozmowa behawioralna korzysta z Twojego **banku historii STAR** (tabela `STAR_STORY`): rekruter dobiera
  pytanie, Ty odpowiadasz, LLM sprawdza, czy są Situation, Task, Action, Result i liczby w Result.
