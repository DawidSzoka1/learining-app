# 1. Architektura

Styl: **modularny monolit** (jedna aplikacja Django podzielona na moduły z wyraźnymi granicami) + osobne
procesy tam, gdzie wymaga tego izolacja albo czas działania (worker graderów, sandboxy, VM labowa, Ollama).
Uzasadnienie w [ADR-0001](adr/0001-modularny-monolit.md).

## 1.1 C4: Context

```mermaid
C4Context
title Kontekst: learn-platform
Person(dawid, "Dawid", "Uczy się DevOps/SRE; komputer w domu, telefon w drodze")
System(platform, "learn-platform", "Lekcje, quizy, fiszki FSRS, gradery, laby, plan 24 mies., dashboard")
System_Ext(roadmap, "roadmap.sh (GitHub)", "Repozytorium kamranahmedse/developer-roadmap: struktura tematów")
System_Ext(github, "GitHub", "Repozytoria projektów portfolio, GitHub Actions")
System_Ext(push, "Usługa Web Push (FCM)", "Dostarcza powiadomienia do Chrome na Androidzie")
System_Ext(tailscale, "Tailscale (opcjonalnie)", "VPN telefon ↔ komputer, HTTPS dla *.ts.net")
System_Ext(aws, "AWS Free Tier (opcjonalnie)", "Tylko oznaczone ćwiczenia; domyślnie LocalStack")
Rel(dawid, platform, "Uczy się, rozwiązuje zadania", "HTTPS (przeglądarka, PWA, CLI)")
Rel(platform, roadmap, "Importuje strukturę tematów", "git clone")
Rel(platform, push, "Wysyła przypomnienia", "Web Push / VAPID")
Rel(dawid, tailscale, "Łączy telefon z domem")
Rel(platform, github, "Sprawdza stan repo projektów portfolio", "API (opcjonalnie)")
Rel(dawid, aws, "Wybrane ćwiczenia, z auto-sprzątaniem")
```

## 1.2 C4: Container

```mermaid
C4Container
title Kontenery: learn-platform (komputer z Pop!_OS + telefon)
Person(dawid, "Dawid")
System_Boundary(pc, "Komputer (docker compose)") {
  Container(caddy, "Caddy", "Go", "Reverse proxy, HTTPS, serwuje statyczny PWA")
  Container(spa, "Web/PWA", "React + TypeScript + Vite", "UI na komputer i telefon; offline: Service Worker + IndexedDB")
  Container(api, "API", "Django 5 + DRF + Channels (ASGI)", "Modularny monolit: treść, postęp, FSRS, sync, gradery, plan")
  Container(worker, "Worker", "Celery", "Ocenianie, LLM, import roadmap.sh, raporty, push")
  Container(beat, "Scheduler", "Celery beat", "Codzienne/tygodniowe zadania: raport, push, backup")
  ContainerDb(pg, "PostgreSQL 16", "SQL", "Treść (snapshot), postęp, logi powtórek, próby")
  ContainerDb(redis, "Redis", "", "Kolejka Celery, kanały WebSocket")
  Container(sandbox, "Sandbox kodu", "Docker + gVisor (runsc)", "Krótkotrwały kontener na jedno uruchomienie, bez sieci")
  Container(lab, "VM labowa", "Incus (KVM) + lab-agent", "Środowiska DevOps: Docker, k3d, LocalStack, break-fix; snapshoty")
  Container(ollama, "Ollama", "GPU RTX 5080", "Lokalny LLM: ocena odpowiedzi, rekruter, podpowiedzi")
  Container(content, "Repo treści", "git, Markdown + YAML", "Content as code; walidowane przed importem")
}
System_Boundary(phone, "Telefon (Android)") {
  Container(pwa, "PWA offline", "Service Worker + IndexedDB (Dexie)", "Paczka powtórek, ts-fsrs, kolejka wyników do synchronizacji")
}
Container_Ext(cli, "CLI learn", "Python (Typer)", "W terminalu hosta i w VM: learn start/check/hint/submit")
Rel(dawid, caddy, "HTTPS")
Rel(dawid, pwa, "Powtórki 5–15 min")
Rel(pwa, caddy, "Sync gdy w zasięgu", "HTTPS przez Tailscale lub LAN")
Rel(caddy, api, "/api, /ws")
Rel(api, pg, "ORM")
Rel(api, redis, "")
Rel(worker, sandbox, "docker run --runtime=runsc", "Docker API")
Rel(worker, lab, "incus exec / snapshot", "Incus API")
Rel(worker, ollama, "HTTP /api/chat (JSON schema)")
Rel(api, content, "import + walidacja")
Rel(cli, caddy, "REST z tokenem")
```

### Odpowiedzialności kontenerów

| Kontener | Odpowiada za | Nie robi |
|---|---|---|
| **Caddy** | TLS (certyfikat Tailscale albo lokalne CA), routing `/` → PWA, `/api` i `/ws` → API, nagłówki bezpieczeństwa | logiki |
| **Web/PWA** | wszystkie ekrany; na telefonie tylko podzbiór „Powtórki” działa offline | oceniania kodu (to robi serwer) |
| **API** | dane, reguły domeny, autoryzacja, przyjmowanie prób, WebSocket terminala i rozmowy z rekruterem | długich zadań (oddaje je do workera) |
| **Worker** | uruchamianie graderów, rozmowy z Ollamą, import roadmap.sh, raport tygodniowy, push, backup | wystawiania HTTP |
| **PostgreSQL** | jedyne źródło prawdy o postępie | |
| **Sandbox kodu** | wykonanie kodu Pythona/SQL z limitami, bez sieci | trzymania stanu (ginie po uruchomieniu) |
| **VM labowa** | środowiska DevOps i break-fix; izoluje Docker/K8s od hosta i jest przywracana ze snapshotu | dostępu do danych platformy |
| **Ollama** | inferencja LLM na GPU | decyzji „zaliczone/niezaliczone” bez reguł (patrz [06-llm.md](06-llm.md)) |
| **CLI `learn`** | praca we własnym terminalu: pobranie zadania, `check`, podpowiedzi | |

### Profile docker compose

| Profil | Usługi | Polecenie |
|---|---|---|
| `core` (domyślny) | caddy, api, worker, beat, postgres, redis | `docker compose up -d` |
| `llm` | ollama | `docker compose --profile llm up -d` |
| `lab` | lab-agent-proxy (VM Incus startuje osobno: `learn lab up`) | `docker compose --profile lab up -d` |
| `obs` | prometheus, grafana, loki, promtail | `docker compose --profile obs up -d` |

„Jedno polecenie”: `make up` = `docker compose --profile core --profile llm up -d` (+ `learn lab up`, gdy potrzebny lab).

## 1.3 C4: Component (API)

```mermaid
C4Component
title Komponenty modułów API (Django apps)
Container_Boundary(api, "API (Django)") {
  Component(content, "content", "app", "Katalog: ścieżki, moduły, lekcje, elementy; import z repo; walidator; import roadmap.sh")
  Component(learning, "learning", "app", "Próby, ukończenia, mastery, odblokowywanie (graf prerekwizytów)")
  Component(srs, "srs", "app", "FSRS (py-fsrs): stany kart, logi powtórek, kolejka na dziś")
  Component(sync, "sync", "app", "Paczka offline, push logów z telefonu, pull zmian (kursor)")
  Component(grading, "grading", "app", "Rejestr pluginów graderów, dispatcher, wyniki, podpowiedzi")
  Component(labs, "labs", "app", "Cykl życia środowisk, snapshoty, WebSocket terminala, learn check")
  Component(llm, "llm", "app", "Klient Ollamy, prompty, rubryki, walidacja JSON, fallback")
  Component(interview, "interview", "app", "Symulacje rozmów, bank historii STAR")
  Component(planning, "planning", "app", "Plan 24 mies., kamienie milowe, gotowość, raport tygodniowy, prognoza")
  Component(notify, "notify", "app", "Web Push (VAPID), harmonogram przypomnień, streak")
  Component(accounts, "accounts", "app", "Login, tokeny urządzeń, backup/eksport")
}
Rel(learning, srs, "nowe karty po lekcji")
Rel(learning, grading, "wynik próby")
Rel(grading, labs, "zadania DevOps")
Rel(grading, llm, "pytania otwarte, system design")
Rel(planning, learning, "mastery, czas")
Rel(planning, srs, "prognoza powtórek")
Rel(sync, srs, "logi powtórek")
Rel(notify, planning, "streak, plan dnia")
```

Zasady granic modułów (żeby monolit został modularny):
- moduł udostępnia innym tylko `services.py` (funkcje) i zdarzenia (Django signals / outbox), nie modele;
- zależności tylko w dół: `planning → learning → srs/grading → labs/llm`; `content` nie zależy od nikogo;
- test architektury (`import-linter`) w CI pilnuje tych reguł.

## 1.4 Część mobilna i synchronizacja

**Model:** offline-first, **append-only log zdarzeń** po stronie telefonu, serwer jako źródło prawdy.
Szczegóły tabel w [03-model-danych.md](03-model-danych.md), decyzja w [ADR-0004](adr/0004-pwa-offline-first.md).

```mermaid
sequenceDiagram
  participant P as PWA (telefon)
  participant SW as Service Worker
  participant DB as IndexedDB (Dexie)
  participant A as API /sync
  Note over P,A: W domu albo przez Tailscale (komputer włączony)
  P->>A: GET /sync/bundle?since=cursor
  A-->>P: treść powtórek (karty, pytania zamknięte), stany FSRS, nowy cursor
  P->>DB: zapis paczki (np. 14 dni powtórek z wyprzedzeniem)
  Note over P,DB: Offline (autobus, siłownia)
  P->>DB: ocena karty → ts-fsrs liczy nowy stan lokalnie
  P->>DB: review_log (uuid, card_id, rating, reviewed_at, device_id)
  Note over P,A: Powrót do sieci (Background Sync / przy otwarciu)
  SW->>A: POST /sync/push [review_logs...] (idempotentne po uuid)
  A->>A: zapis logów, ponowne przeliczenie stanu karty z całej historii (py-fsrs)
  A-->>SW: ok + stany kart po przeliczeniu + nowy cursor
  SW->>DB: nadpisz lokalne stany wersją serwera
```

Dlaczego nie ma konfliktów: telefon i komputer nigdy nie wysyłają „nowego stanu karty”, tylko **zdarzenia
ocen**. Serwer łączy logi z obu urządzeń, sortuje po `reviewed_at` i przelicza stan od zera. Ustawienia
(np. godzina przypomnienia) to jedyne dane typu „ostatni zapis wygrywa”.

**Paczka offline** zawiera tylko to, co ma sens na telefonie: fiszki, quizy zamknięte, „co robi ta komenda”,
„co jest nie tak w tym YAML-u”. Zadania z kodem, laby i pytania otwarte z LLM zostają na komputerze.

**Dostęp do serwera z telefonu:**
1. **Tailscale (zalecane):** `tailscale serve --bg --https=443 http://localhost:8080` daje adres
   `https://pc.<tailnet>.ts.net` z prawdziwym certyfikatem. Port nie jest wystawiony do internetu.
2. **Bez Tailscale:** WireGuard (`wg-quick`) na komputerze + w aplikacji WireGuard na telefonie, adres w sieci
   `10.8.0.0/24`, HTTPS z lokalnym CA (`mkcert`, certyfikat CA zainstalowany na telefonie).
3. **Tylko LAN:** to samo co 2, ale bez tunelu, gdy telefon jest w domowym Wi-Fi.

PWA wymaga HTTPS (Service Worker działa tylko w „secure context”), dlatego każdy wariant ma TLS.

**Powiadomienia:** Web Push z kluczami VAPID. Serwer wysyła żądanie do usługi push Google (ruch wychodzący,
nic nie jest otwierane na zewnątrz). Działa tylko wtedy, gdy komputer jest włączony o godzinie przypomnienia.
Zapasowo: lokalne przypomnienie w kalendarzu telefonu (plik `.ics` generowany przez platformę), które działa
zawsze. Szczegóły w [ADR-0004](adr/0004-pwa-offline-first.md).

**Anki jako uzupełnienie** (porównanie w [ADR-0005](adr/0005-anki-eksport.md)): eksport talii `.apkg`
(genanki) jest wspierany jako kopia zapasowa i alternatywa, ale **postęp z Anki nie wraca** do platformy.
Główną aplikacją na telefonie jest PWA.

## 1.5 Bezpieczeństwo dostępu

- Żadnego portu otwartego do internetu: Caddy nasłuchuje na `127.0.0.1` i na interfejsie Tailscale/WireGuard.
- Logowanie: hasło (Argon2) + sesja w ciasteczku `Secure; HttpOnly; SameSite=Strict` w przeglądarce;
  **tokeny urządzeń** (losowe, przechowywane jako hash, odwoływalne) dla PWA na telefonie i dla CLI.
- Tailscale ACL: do portu 443 komputera ma dostęp tylko telefon Dawida.
- Dane z laboratoriów nigdy nie mają dostępu do bazy platformy: VM labowa i sandboxy są w osobnych sieciach.
