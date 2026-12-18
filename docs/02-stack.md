# 2. Stack technologiczny

Kryteria wyboru, w tej kolejności: 0 zł i open source; mieści się na komputerze; znasz to już albo
**nauka tego jest częścią celu** (DevOps/SRE); prostota dla jednego użytkownika.

| Element | Wybór | Dlaczego | Odrzucone alternatywy (dlaczego) |
|---|---|---|---|
| Backend | **Django 5 + DRF** | znasz go z KinderManage; admin za darmo (podgląd treści i prób); ORM + migracje; dojrzały | **FastAPI**: szybszy start, ale bez admina, auth i migracji trzeba składać samemu. **Go**: dobry język dla SRE, ale nauka języka i budowa naraz spowolni MVP |
| Czas rzeczywisty | **Django Channels** (ASGI, Daphne/Uvicorn) | terminal w przeglądarce i rozmowa z rekruterem przez WebSocket; znasz z KinderManage | **SSE**: tylko w jedną stronę, terminal wymaga dwukierunkowego. **osobna usługa Node**: drugi język i drugi proces bez potrzeby |
| Kolejka zadań | **Celery + Redis** | ocena kodu, LLM i laby trwają sekundy–minuty; znasz Celery; standard w ofertach pracy | **RQ / Huey**: prostsze, ale mniej wiedzy przydatnej w pracy. **Django-Q2**: mała społeczność |
| Baza | **PostgreSQL 16** | JSONB na wyniki graderów i payloady elementów; doświadczenie przydatne na rozmowach | **SQLite**: wystarczyłby dla 1 użytkownika, ale gorzej znosi równoległe zapisy workera i API; zostaje jako tryb testów |
| Frontend | **React + TypeScript + Vite** | znasz React i TS; jeden kod na komputer i telefon | **HTMX + szablony Django**: mniej kodu, ale offline-first z IndexedDB i FSRS po stronie klienta jest wtedy bardzo trudny. **Flutter/React Native**: wymaga budowania APK i aktualizacji poza sklepem |
| Stan i dane w UI | **TanStack Query + Zustand** | cache zapytań + mały globalny stan | **Redux Toolkit**: za ciężki dla jednej osoby |
| Offline | **vite-plugin-pwa (Workbox) + Dexie (IndexedDB)** | Service Worker, cache aplikacji, kolejka synchronizacji | **localStorage**: limit ok. 5 MB i brak zapytań. **PouchDB/CouchDB**: pełna replikacja to przerost formy dla logu zdarzeń |
| Algorytm powtórek | **FSRS: `py-fsrs` (serwer) + `ts-fsrs` (telefon)** | nowoczesny, używany w Anki; obie biblioteki z tego samego projektu open-spaced-repetition | **SM-2**: prostszy, ale wyraźnie gorzej dobiera odstępy. **Leitner**: tylko na start, za mało precyzyjny |
| Edytor kodu | **CodeMirror 6** | lekki, działa na telefonie, łatwe tryby YAML/Python/SQL | **Monaco**: świetny na komputerze, ale ciężki i słaby na telefonie |
| Terminal w przeglądarce | **xterm.js** + WebSocket → `incus exec` | standard (używa go m.in. VS Code); PTY w VM labowej | **ttyd/Wetty**: osobna usługa na port, trudniej powiązać z sesją zadania |
| Diagramy | **Mermaid** (render w UI) | system design jako tekst = łatwy do oceny przez LLM i do trzymania w git | **draw.io/Excalidraw**: format binarno-JSON trudny do oceny automatycznej |
| Sandbox kodu | **Docker + gVisor (`runsc`)**, bez sieci, limity cgroups | silna izolacja przy prostocie Dockera ([ADR-0003](adr/0003-sandbox.md)) | **Judge0**: gotowy, ale osobny stos (własna baza, Redis), mniej elastyczny i miał podatności ucieczki z sandboxa. **Firecracker**: najlepsza izolacja, ale własne obrazy kernela/rootfs i orkiestracja to osobny projekt |
| Środowiska DevOps | **Incus (VM KVM) + snapshoty** | prawdziwy Linux z systemd i Dockerem w środku; przywracanie stanu w sekundach; host nietknięty | **kind/k3d bezpośrednio na hoście**: wymaga uprzywilejowanych kontenerów na hoście. **Vagrant + VirtualBox**: wolniejszy, VirtualBox kłóci się z KVM |
| Kubernetes w labach | **k3d** (k3s w Dockerze) w VM | najlżejszy wieloznodowy klaster (ok. 1,5–3 GB) | **kind**: podobny, ale cięższy; zostaje jako opcja dla zadań pod CKA. **minikube**: jeden węzeł, cięższy |
| Chmura lokalnie | **LocalStack (community) + MinIO** | darmowe emulatory S3, IAM, Lambda, SQS, DynamoDB; Terraform działa z nimi | **Moto**: tylko do testów w Pythonie, bez API dla Terraform/CLI tak wygodnego jak LocalStack |
| IaC i konfiguracja | **Terraform (lub OpenTofu) + Ansible** | to, czego wymagają oferty; OpenTofu jako w pełni otwarty zamiennik | **Pulumi**: mniej popularny w ofertach |
| LLM | **Ollama** + modele 8–14B w Q4 | jedno polecenie, API z wymuszaniem JSON Schema, wsparcie GPU w kontenerze ([06-llm.md](06-llm.md)) | **vLLM**: szybszy przy wielu użytkownikach, ale cięższy w konfiguracji i zjada całe VRAM. **llama.cpp server**: dobry, ale ręczne zarządzanie modelami |
| Reverse proxy, TLS | **Caddy** | automatyczny TLS, prosty Caddyfile; znasz go z KinderManage | **Nginx**: będzie w lekcjach, ale do własnej usługi Caddy jest prostszy. **Traefik**: lepszy przy wielu usługach w K8s |
| VPN | **Tailscale (darmowy plan)**, zapasowo **WireGuard** | zero konfiguracji NAT, HTTPS dla `*.ts.net`, ACL | **otwarty port + DDNS**: wystawia platformę do internetu, wbrew wymaganiom |
| Powiadomienia | **Web Push (VAPID, `pywebpush`)** + plik `.ics` | działa z PWA bez aplikacji ze sklepu | **ntfy**: dobry, ale druga aplikacja na telefonie i telefon musi widzieć serwer |
| Eksport do Anki | **genanki** | generuje `.apkg` w Pythonie | **AnkiConnect**: wymaga uruchomionego Anki na komputerze |
| CLI | **Typer + httpx + rich** | Python, czytelne komendy, kolory | **Click**: niżej poziomu, więcej kodu. **Bash**: trudno o testy |
| Walidacja treści | **Pydantic v2 + JSON Schema** | jedna definicja schematu → walidator, typy TS (`json-schema-to-typescript`) i podpowiedzi w IDE | **Cerberus/voluptuous**: brak generowania typów dla frontendu |
| Testy | **pytest, Vitest, Playwright** | standard; Playwright testuje też tryb offline PWA | **Cypress**: gorzej z Service Workerem |
| CI | **GitHub Actions** (+ lokalnie `act`) | i tak są w programie nauki; darmowe dla publicznego repo | **GitLab CI**: będzie w lekcjach, ale repo trzymasz na GitHubie |
| Monitoring platformy | **Prometheus + Grafana + Loki** (profil `obs`) | monitorujesz własną platformę = praktyka SRE na prawdziwym systemie | **ELK**: za ciężki na 32 GB obok LLM i K8s |
| Backup | **pg_dump + restic** (do lokalnego dysku/pendrive'a) | szyfrowane, przyrostowe kopie | **tylko pg_dump**: brak deduplikacji i szyfrowania |
| Uruchamianie | **Docker Engine + docker compose** + `Makefile` | jedno polecenie; GPU przez `nvidia-container-toolkit` | **Docker Desktop**: brak GPU w kontenerach na Linuksie. **Kubernetes od razu**: nadmiar na start; platforma przeniesie się na k3s w etapie 6 jako ćwiczenie |
