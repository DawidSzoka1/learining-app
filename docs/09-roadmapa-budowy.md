# 9. Roadmapa budowy platformy

Zasady:
- **Budowa to nauka.** Każdy etap ma kolumnę „ćwiczysz przy tym”, zgodną z planem nauki z
  [10-plan-nauki-24m.md](10-plan-nauki-24m.md). Czas budowy liczy się jako praktyka Pythona, Dockera, CI/CD, K8s.
- **Limit czasu:** budowa to maks. ok. 1/3 czasu nauki (ok. 2–3 h tygodniowo przy obecnym planie). Algorytmy
  i lekcje DevOps idą dalej obok, na obecnych materiałach, aż platforma je przejmie.
- **Najpierw treść, potem funkcje:** nowa funkcja wchodzi dopiero, gdy jest dla niej treść, której użyjesz w tym tygodniu.
- Każdy etap kończy się działającą wersją używaną na co dzień (bez „wielkiego wdrożenia” na końcu).

**Kiedy (według planu nauki):** budowa zaczyna się w **maju 2027** (piątki). Etap 0: maj 2027, etap 1 (MVP):
lipiec–sierpień 2027, etap 2: wrzesień–październik, etap 3: październik–listopad, etap 4: listopad 2027 –
styczeń 2028, etap 5: luty 2028, etap 6: luty–marzec 2028 (= projekt portfolio 3). Konkretne tygodnie są
w [12-cele-2027.md](12-cele-2027.md) i [13-cele-2028.md](13-cele-2028.md). Do tego czasu nauka idzie na obecnych
materiałach (`devopsLearning/`, Anki, kalendarz).

Tygodnie liczone przy ok. 2–3 h budowy tygodniowo. Jeśli odpowiedź na pytanie 4 z [README](README.md) będzie
„mniej czasu”, całość przesuwa się proporcjonalnie.

## Etap 0: fundament (tydzień 1–2)

| Zadania | Gotowe, gdy |
|---|---|
| Przejście z Docker Desktop na Docker Engine; `nvidia-container-toolkit`; test GPU w kontenerze | `docker run --gpus all ... nvidia-smi` pokazuje RTX 5080 |
| Repo `learn-platform`, `Makefile`, `docker-compose.yml` (core: caddy, api, postgres, redis), pre-commit | `make up` uruchamia stronę „hello” |
| GitHub Actions: lint + testy (puste) | zielony CI na każdym pushu |
| Tailscale (albo WireGuard) + `tailscale serve` | strona otwiera się na telefonie przez `https://…ts.net` z kłódką |
| `learn doctor` (pierwsza wersja CLI) | sprawdza Docker Engine, GPU, miejsce na dysku, VPN |

Ćwiczysz przy tym: Linux (sterowniki, systemd), Docker, Compose, Git, GitHub Actions, sieć (VPN, TLS).

## Etap 1: MVP: lekcje, quizy, fiszki na telefonie (tydzień 3–7)

| Zadania | Gotowe, gdy |
|---|---|
| Modele Pydantic treści + JSON Schema + `learn content validate` (reguły 1–5 i 8–10 z [04](04-format-tresci.md)) | walidator odrzuca 10 przygotowanych błędnych plików testowych |
| Import treści do bazy, stałe `id`, `content_hash` | `learn content import` jest idempotentny |
| Migracja obecnych materiałów: lekcje Linuxa 1–2, fiszki z Anki, teoria 12 modułów algorytmów (bez zadań kodu) | wszystkie przechodzą walidator |
| Widok lekcji: kroki + quizy (plugin `quiz`, inline) z natychmiastową odpowiedzią i wyjaśnieniem | lekcja Linux 2 do przejścia w przeglądarce od początku do końca |
| `srs`: karty z ukończonych lekcji, FSRS (py-fsrs), sesja powtórek w przeglądarce | kolejka „na dziś” zgadza się z ręcznym przeliczeniem na 3 przykładach |
| PWA: instalacja na telefonie, paczka offline, `ts-fsrs`, outbox, `/sync/bundle` i `/sync/push` | **test:** tryb samolotowy, 20 ocen, powrót do sieci → logi na serwerze, brak duplikatów po ponownym wysłaniu |
| Dashboard v1: streak, minuty dziennie, ukończone lekcje, powtórki | widoczny na telefonie i komputerze |
| Eksport `.apkg` (genanki) | talia otwiera się w AnkiDroid |
| Backup: `learn backup create` (pg_dump + restic) | udany test odtworzenia na czystej bazie |

Ćwiczysz przy tym: Python (Pydantic, typowanie, pytest), Django/DRF, TypeScript, Service Worker, testy kontraktowe.
**Od końca etapu 1 platforma zastępuje `postep.md` i Anki.**

## Etap 2: zadania z kodem i postęp (tydzień 8–11)

| Zadania | Gotowe, gdy |
|---|---|
| Obraz `learn/python-runner` + gVisor (`runsc`) + harness (testy, limity, JSON) | testy bezpieczeństwa przechodzą: brak sieci, brak zapisu poza `/tmp`, fork bomb ubity przez `pids-limit`, `while True` ubity po limicie |
| Plugin `code_python` + Celery + wynik przez WebSocket | wynik w UI w < 5 s dla typowego zadania |
| Edytor CodeMirror, testy jawne/ukryte, podpowiedzi 1–3, „poddaję się” | zadanie z lekcji 01 algorytmów przechodzi całą ścieżkę |
| CLI: `learn task get/test/submit/hint` | rozwiązanie w PyCharm i wysłanie z terminala |
| Migracja wszystkich zadań algorytmów (12 modułów, 3 powtórki, trening) | walidator uruchamia rozwiązania w sandboxie: 100% zielone |
| Mastery, graf prerekwizytów, odblokowywanie, pomiar złożoności (ostrzeżenie) | moduł odblokowuje się po sprawdzianie ≥ 80% |
| Raport tygodniowy v1 | w niedzielę w UI: co zrobione, słabe tematy, co powtórzyć |

Ćwiczysz przy tym: Docker security (seccomp, cgroups, gVisor), Celery, asyncio, algorytmy (pisząc testy do własnych zadań).

## Etap 3: lokalny LLM (tydzień 12–14)

| Zadania | Gotowe, gdy |
|---|---|
| Profil `llm`: Ollama z GPU, `learn llm pull` | model 14B odpowiada w kontenerze z GPU |
| Plugin `llm_rubric`: prompt, JSON Schema, weryfikacja cytatów, podwójny przebieg, fallback | pusta i nie na temat odpowiedź zawsze dostaje 0 pkt |
| `learn llm eval` z 30 ręcznie ocenionymi odpowiedziami | zgodność ≥ 85%; wybrany model zapisany w konfiguracji |
| Pytania otwarte w lekcjach; propozycje fiszek do akceptacji | działa z LLM i w trybie fallback |
| Web Push + plik `.ics` z planem nauki | przypomnienie o 17:20 na telefonie |

Ćwiczysz przy tym: GPU w kontenerach, praca z LLM, projektowanie promptów i ewaluacja.

## Etap 4: laby DevOps i break-fix (tydzień 15–20)

| Zadania | Gotowe, gdy |
|---|---|
| Incus + profil `linux-basic` + snapshot `clean` (`learn lab build`) | restore + start w < 30 s |
| `lab-agent`, `setup.sh`/`check.py`, plugin `devops_lab` | zadanie `chmod-deploy` z [04](04-format-tresci.md) działa w UI i przez `learn check` |
| Terminal w przeglądarce (xterm.js + WS + `incus exec`) | `vim`, `htop` i `Ctrl+C` działają poprawnie |
| Sieć labowa bez internetu + cache (registry, apt-cacher-ng) | `docker pull` w VM działa z cache, `curl example.com` nie |
| Profil `docker` + 10 labów Linux/Docker + 5 break-fixów z postmortemem | wszystkie przechodzą walidator (check nie zalicza czystego środowiska) |
| Plugin `sql` | 10 zadań SQL |

Ćwiczysz przy tym: KVM/VM, cloud-init, sieć (bridge, NAT, DNS), Bash, troubleshooting (pisząc break-fixy uczysz się podwójnie).

## Etap 5: Kubernetes, chmura lokalna, plan 24 mies. (tydzień 21–27)

| Zadania | Gotowe, gdy |
|---|---|
| Profil `k8s` (k3d w VM) i `aws-local` (LocalStack + MinIO, Terraform) | lab „Deployment ma 3 repliki” i „terraform plan bez zmian” działają |
| Zadania wymagające prawdziwego AWS: flaga, ostrzeżenia, tagi, auto-destroy | test: zasób z tagiem znika po zakończeniu zadania |
| `learn roadmap sync` + `roadmap-map.yaml` + raport pokrycia | dashboard pokazuje % pokrycia devops/linux/docker/kubernetes |
| Plan 24 mies. w bazie, kamienie milowe, prognoza 🟢/🟡/🔴 | prognoza liczy się z ostatnich 4 tygodni |
| Gotowość do rekrutacji (SKILL_CHECK z regułami) | % gotowości dla ról DevOps/SRE/Platform |

Ćwiczysz przy tym: Kubernetes, Terraform, AWS (lokalnie), parsowanie danych, modelowanie.

## Etap 6: system design, rozmowy, platforma na Kubernetesie (tydzień 28–36)

| Zadania | Gotowe, gdy |
|---|---|
| System design: edytor Markdown + Mermaid, rubryka, porównanie ze wzorcem | 5 zadań (np. skracacz linków, system powiadomień, pipeline logów) |
| Symulator rozmów (techniczna, system design, behawioralna) + bank STAR | pełna rozmowa 30 min z oceną |
| **Platforma na k3s**: Helm chart, ArgoCD (GitOps), Prometheus + Grafana + Loki, SLO dla platformy (np. „99% ocen kodu < 10 s”), alerty | `git push` → ArgoCD wdraża; dashboard SLO; ćwiczony restore z backupu |

Ćwiczysz przy tym: Helm, GitOps, observability, SLO/SLI, incydenty na własnym systemie.
**To jest projekt portfolio nr 3** (patrz [10-plan-nauki-24m.md](10-plan-nauki-24m.md)).

## Po etapie 6
Rozwój tylko według potrzeb z raportów tygodniowych (pomysły w [11-ryzyka.md](11-ryzyka.md), sekcja
„Opcjonalne rozszerzenia”).
