# learn-platform: projekt architektury

Prywatna platforma do nauki na 24 miesiące: od obecnego poziomu (junior Python/Django) do pracy jako
DevOps / SRE / Platform Engineer w firmie Big Tech. Ten katalog to **projekt**, nie implementacja.

> **Aktualizacja 18.12.2026:** działająca wersja to statyczna PWA + CLI (ADR-0009, 0 zł). Plan nauki kończy się
> w czerwcu 2028: obowiązuje [15-metoda-i-plan.md](15-metoda-i-plan.md) i `content/plan.yaml`. Dokumenty 01–13
> opisują pełny stos na później.

## Spis dokumentów

| Nr | Dokument | Co zawiera |
|---|---|---|
| 0 | [README.md](README.md) | założenia, pytania otwarte, zużycie zasobów |
| 1 | [01-architektura.md](01-architektura.md) | C4: Context, Container, Component; część mobilna i synchronizacja |
| 2 | [02-stack.md](02-stack.md) | stack z uzasadnieniem i odrzuconymi alternatywami |
| 3 | [03-model-danych.md](03-model-danych.md) | model danych, diagram ER, FSRS, synchronizacja offline |
| 4 | [04-format-tresci.md](04-format-tresci.md) | specyfikacja „content as code”, walidator, import roadmap.sh, przykładowa lekcja |
| 5 | [05-gradery-sandbox.md](05-gradery-sandbox.md) | system graderów, izolacja, sekwencje, timeouty, błędy |
| 6 | [06-llm.md](06-llm.md) | lokalny LLM: modele, prompty, rubryki, fallback |
| 7 | [07-api-cli.md](07-api-cli.md) | REST API, WebSockety, komendy CLI `learn` |
| 8 | [08-struktura-repo.md](08-struktura-repo.md) | drzewo katalogów |
| 9 | [adr/](adr/) | 8 decyzji architektonicznych (ADR) |
| 10 | [09-roadmapa-budowy.md](09-roadmapa-budowy.md) | etapy budowy platformy z kryteriami „gotowe” |
| 11 | [10-plan-nauki-24m.md](10-plan-nauki-24m.md) | 24-miesięczny plan nauki zmapowany na moduły |
| 12 | [11-ryzyka.md](11-ryzyka.md) | ryzyka, ograniczenia, opcjonalne rozszerzenia |
| 13 | [12-cele-2027.md](12-cele-2027.md) | cele miesięczne i tygodniowe: grudzień 2026 – grudzień 2027 |
| 14 | [13-cele-2028.md](13-cele-2028.md) | cele miesięczne i tygodniowe: 2028 |
| 16 | [15-metoda-i-plan.md](15-metoda-i-plan.md) | **aktualne**: metoda nauki, proporcje, plan do 06.2028, rozstrzygnięte niespójności |
| 17 | [16-pisanie-tresci.md](16-pisanie-tresci.md) | zasady pisania i weryfikacji treści |
| 15 | [14-zrodla.md](14-zrodla.md) | darmowe źródła (roadmap.sh, NeetCode, LeetCode, SadServers, Killercoda, SRE Book…) i jak ich używać |

---

## 1. Założenia

Przyjąłem je tam, gdzie wymagania czegoś nie rozstrzygają. Każde można zmienić; najważniejsze są w pytaniach niżej.

1. **Jeden użytkownik**, dwa urządzenia: komputer (serwer + praca) i telefon (powtórki offline).
2. **Telefon z Androidem** i Chrome. Na iPhonie PWA też działa, ale z ograniczeniami (push od iOS 16.4,
   tylko po dodaniu do ekranu; IndexedDB bywa czyszczona po ok. 7 dniach bez otwierania).
3. **Komputer nie działa 24/7.** Telefon musi być w pełni samodzielny przez kilka dni (offline-first),
   a synchronizacja i powiadomienia działają, gdy komputer jest włączony.
4. **Czas nauki:** ok. 75 min dziennie 5 dni w tygodniu + 45 min w sobotę (obecny plan). Budowa platformy
   jest częścią nauki, nie dodatkiem (patrz [09-roadmapa-budowy.md](09-roadmapa-budowy.md)).
5. **Docker Engine zamiast Docker Desktop.** Na komputerze jest teraz Docker Desktop (`docker compose version`
   pokazuje `-desktop`). Docker Desktop na Linuksie działa w osobnej maszynie wirtualnej i **nie przekazuje
   GPU do kontenerów**, a do tego dzieli RAM z VM. Ollama z GPU i labowe klastry wymagają natywnego
   Docker Engine + `nvidia-container-toolkit`. To pierwsze zadanie etapu 0.
6. **Sterownik NVIDIA:** RTX 5080 (architektura Blackwell) wymaga nowego sterownika (gałąź 570 lub nowsza)
   i CUDA 12.8+. Pop!_OS 22.04 je dostarcza przez `system76-driver-nvidia`; do sprawdzenia `nvidia-smi`.
   Pop!_OS 22.04 jest starsze; przejście na 24.04 można zrobić później, projekt od tego nie zależy.
7. **Materiał po polsku**, terminy i kod po angielsku. Pytania „jak na rozmowie” częściowo po angielsku.
8. **Obecne materiały są migrowane**: 12 modułów algorytmów (`devopsLearning/algorytmy`), lekcje Linuksa,
   fiszki Anki, `postep.md`. Platforma przejmuje rolę `postep.md`.

## 2. Pięć pytań, które najbardziej zmieniłyby projekt

**Odpowiedzi (17.12.2026):**
1. **Android.** Założenie 2 potwierdzone: PWA w Chrome, Web Push działa, IndexedDB jest trwała.
2. **Komputer nie działa cały czas.** Założenie 3 potwierdzone: offline-first, a synchronizacja i push tylko
   przy włączonym komputerze. Przypomnienia idą też do kalendarza w telefonie (`.ics`), żeby działały zawsze.
3. **Tailscale: tak** (darmowe konto). Domyślny dostęp z telefonu to `tailscale serve` z HTTPS dla `*.ts.net`.
   WireGuard zostaje tylko jako plan awaryjny.
4. **Czas na budowę:** zostaje założenie ok. 2–3 h tygodniowo (piątki). Budowa zaczyna się później, w maju 2027;
   MVP na telefonie w sierpniu 2027 (szczegóły w [09-roadmapa-budowy.md](09-roadmapa-budowy.md)).
5. **Cel: wszystko, co przybliża do pracy w dużej firmie.** W planie oznacza to dwie ścieżki naraz: główna to
   DevOps/SRE/Platform, a zapasowa to backend w Pythonie (Twój obecny profil). Algorytmy zostają na wysokim
   priorytecie (Pn/Śr), bo w Big Tech sprawdzają je na każdym stanowisku. System design obejmuje zarówno
   infrastrukturę, jak i backend. Szczegóły w [10-plan-nauki-24m.md](10-plan-nauki-24m.md).

Pytania w pierwotnym brzmieniu:

1. **Android czy iPhone?** Na iPhonie zmienia się podejście do powiadomień i trwałości danych offline
   (wtedy mocniejszy argument za eksportem do Anki jako drugą drogą).
2. **Czy komputer może być włączony stale (albo na noc)?** Jeśli tak, synchronizacja i przypomnienia są
   prostsze; jeśli nie, zostaje tak jak w projekcie (offline-first, push tylko gdy komputer działa).
3. **Czy zgadzasz się na darmowe konto Tailscale?** Bez niego zostaje WireGuard z ręczną konfiguracją
   i własnym CA dla HTTPS (działa, ale więcej pracy i gorzej na telefonie).
4. **Ile czasu tygodniowo na budowę platformy?** Projekt zakłada, że budowa zajmuje ok. 1/3 czasu nauki
   w pierwszych 3 miesiącach i jest liczona jako nauka Pythona, Dockera i CI/CD. Jeśli ma być mniej,
   MVP przesuwa się z ok. 5 do ok. 8 tygodni.
5. **Czy cel to wyłącznie DevOps/SRE/Platform**, czy nadal szeroko (backend też)? Od tego zależy waga
   algorytmów i system designu backendowego w planie 24-miesięcznym.

## 3. Szacunkowe zużycie zasobów (32 GB RAM, 16 GB VRAM)

Nie wszystko działa naraz. Usługi są pogrupowane w **profile** `docker compose` (patrz [01-architektura.md](01-architektura.md)).

| Element | RAM | VRAM | Kiedy działa |
|---|---|---|---|
| Pulpit, przeglądarka, IDE (PyCharm) | 6–9 GB | 0,5 GB | zawsze |
| Rdzeń: Caddy, Django (API + Channels), worker, PostgreSQL, Redis | 1,5–2 GB | 0 | zawsze (`core`) |
| Sandbox kodu (kontener na zadanie, gVisor) | 0,3–0,5 GB na uruchomienie | 0 | chwilowo |
| Ollama + model 14B (Q4_K_M) | 2–3 GB | 10–12 GB | profil `llm` |
| Ollama + model 8B (Q4_K_M) | 1,5–2 GB | 6–7 GB | zamiennie |
| VM labowa (Incus, Linux + Docker) | 3–4 GB | 0 | profil `lab` |
| Klaster k3d/kind w VM (1 server + 2 agenty) | +2–3 GB | 0 | lab K8s |
| LocalStack (S3, IAM, EC2-mock, Lambda) | 1–1,5 GB | 0 | lab AWS |
| Prometheus + Grafana + Loki (monitoring samej platformy) | 1–1,5 GB | 0 | profil `obs` |
| **Typowy wieczór: rdzeń + LLM + lab K8s** | **ok. 17–22 GB** | **ok. 11 GB** | |
| **Najgorszy przypadek: wszystko** | **ok. 24–28 GB** | **ok. 12 GB** | możliwe, ale ciasno |

Wniosek: mieści się, pod warunkiem że ciężkie elementy (LLM, lab K8s, LocalStack, monitoring) startują
na żądanie. Obecnie na komputerze zajęte jest ok. 21 GB RAM w spoczynku (Docker Desktop, przeglądarka), więc
przejście na Docker Engine (założenie 5) zwolni zauważalnie pamięci.
