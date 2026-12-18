# 7. API i CLI

REST pod `/api/v1`, JSON, uwierzytelnianie: sesja (przeglądarka) albo nagłówek `Authorization: Token <device-token>`
(PWA na telefonie, CLI). Schemat OpenAPI generowany przez `drf-spectacular` pod `/api/v1/schema/`, z niego
klient TypeScript (`openapi-typescript`).

## 7.1 REST

### Treść
| Metoda i ścieżka | Opis |
|---|---|
| `GET /tracks` | ścieżki z postępem |
| `GET /modules?track=` | moduły: status (locked/available/in_progress/done), mastery, prerekwizyty |
| `GET /modules/{id}` | szczegóły, lekcje, pokryte tematy roadmap.sh |
| `GET /lessons/{id}` | kroki (Markdown) + elementy (bez poprawnych odpowiedzi i testów ukrytych) |
| `POST /lessons/{id}/complete` | oznacza ukończenie, tworzy karty FSRS |
| `GET /roadmap/coverage?map=devops` | drzewo tematów roadmap.sh z pokryciem |

### Odpowiedzi i ocenianie
| Metoda i ścieżka | Opis |
|---|---|
| `POST /attempts` | `{item_id, answer}` → quizy: od razu wynik (200); kod/lab/LLM: `202 {attempt_id}` |
| `GET /attempts/{id}` | wynik, checks, feedback |
| `GET /items/{id}/hints/next` | następna dostępna podpowiedź (lub 403 z warunkiem odblokowania) |
| `POST /items/{id}/give-up` | rozwiązanie wzorcowe, oznaczenie `gave_up` |
| `POST /attempts/{id}/dispute` | „nie zgadzam się z oceną AI” + Twoja ocena |

### Powtórki (FSRS)
| Metoda i ścieżka | Opis |
|---|---|
| `GET /srs/queue?limit=` | karty na dziś (due + nowe w limicie dziennym) |
| `POST /srs/reviews` | `{card_id, rating, reviewed_at, duration_ms, id(uuid)}` |
| `GET /srs/forecast?days=14` | ile powtórek w kolejnych dniach |
| `GET /export/anki.apkg` | talia Anki (jednokierunkowo) |

### Synchronizacja (telefon)
| Metoda i ścieżka | Opis |
|---|---|
| `GET /sync/bundle?since=<cursor>&days=14` | paczka offline: elementy mobilne, stany kart, cursor |
| `POST /sync/push` | lista `review_logs` i lokalnych zmian ustawień; idempotentne |
| `GET /sync/status` | ostatnia synchronizacja urządzeń, kwarantanna logów |

### Laby
| Metoda i ścieżka | Opis |
|---|---|
| `POST /labs` | `{item_id}` → start środowiska (202) |
| `GET /labs/{id}` | status, czas do wygaśnięcia |
| `POST /labs/{id}/check` | uruchamia `check.py` (to samo co `learn check`) |
| `POST /labs/{id}/reset` | przywrócenie snapshotu i ponowny `setup.sh` |
| `DELETE /labs/{id}` | zakończenie i sprzątanie |

### Postęp i plan
| Metoda i ścieżka | Opis |
|---|---|
| `GET /dashboard` | streak, czas, zadania, mastery, słabe obszary, pokrycie roadmapy |
| `GET /plan` | plan 24 mies., kamienie milowe, status 🟢/🟡/🔴, prognoza |
| `GET /readiness?role=sre` | checklista gotowości z dowodami |
| `GET /reports/weekly?week=2027-W05` | raport tygodniowy z rekomendacjami |
| `GET/POST /projects/{id}/criteria` | kryteria projektu portfolio, odhaczanie, linki do repo |
| `GET/POST /certificates` | opcjonalne certyfikaty (płatne, nie wymagane) |

### Rozmowy
| Metoda i ścieżka | Opis |
|---|---|
| `POST /interviews` | `{type: technical|system_design|behavioral, scenario}` |
| `GET/POST /star-stories` | bank historii STAR |

### Konto, urządzenia, backup
| Metoda i ścieżka | Opis |
|---|---|
| `POST /auth/login`, `POST /auth/logout` | sesja przeglądarki |
| `POST /devices` | nowy token urządzenia (pokazywany raz, kod QR dla telefonu) |
| `DELETE /devices/{id}` | odwołanie tokenu |
| `POST /push/subscribe` | subskrypcja Web Push |
| `GET /export/full.zip` | pełny eksport: JSON wszystkich danych postępu + treść |
| `POST /import/full` | odtworzenie z eksportu |

## 7.2 WebSockety (Channels)

| Ścieżka | Do czego |
|---|---|
| `/ws/attempts/{id}` | wynik oceny na żywo (kolejka → wykonywanie → wynik) |
| `/ws/labs/{id}/terminal` | terminal: ramki `stdin`/`stdout`/`resize`, PTY przez `incus exec` |
| `/ws/interviews/{id}` | rozmowa z rekruterem (strumień tokenów z Ollamy) |

## 7.3 CLI `learn`

Instalacja: `pipx install ./cli` (na hoście) i automatycznie w obrazach VM labowej.
Konfiguracja: `~/.config/learn/config.toml` (adres serwera, token urządzenia).

```text
learn login                      # zapisuje token urządzenia (QR albo wklejenie)
learn status                     # streak, plan na dziś, powtórki do zrobienia, aktywny lab

# Treść
learn content validate [ścieżka] # walidator (pre-commit, CI)
learn content import             # walidacja + import do bazy (po git pull)
learn content new lesson <moduł> # szkielet lekcji z poprawnym frontmatterem
learn roadmap sync [--maps ...]  # import/aktualizacja struktury z roadmap.sh + raport różnic

# Zadania z kodem (praca we własnym IDE)
learn task get <item-id>         # pobiera starter.py + tests_public.py do ./<item-id>/
learn task test                  # uruchamia testy jawne lokalnie (bez sandboxa, szybki feedback)
learn task submit                # wysyła do oceny w sandboxie (jawne + ukryte)
learn hint                       # następna podpowiedź dla bieżącego zadania

# Laby DevOps
learn lab up [--profile k8s]     # start VM labowej (Incus)
learn lab start <item-id>        # restore snapshotu + setup.sh
learn shell                      # terminal w VM (incus exec), gdy nie chcesz przeglądarki
learn check                      # weryfikacja stanu końcowego (działa też wewnątrz VM)
learn lab reset | stop | doctor  # reset zadania, zatrzymanie, diagnostyka (KVM, sieć, dysk)
learn lab build <profil>         # budowa obrazu i snapshotu clean

# Powtórki i postęp
learn review                     # sesja fiszek w terminalu (FSRS), gdy nie chcesz telefonu
learn report week                # raport tygodniowy w terminalu
learn readiness --role sre

# Administracja
learn llm pull                   # pobiera modele z konfiguracji
learn llm eval                   # zgodność modelu z ręcznymi ocenami
learn backup create | restore    # pg_dump + restic
learn doctor                     # sprawdza: Docker Engine, GPU, gVisor, Incus, Tailscale, miejsce na dysku
```

Kody wyjścia: `0` zaliczone / OK, `1` niezaliczone, `2` błąd środowiska, `3` brak połączenia z serwerem.
Dzięki temu `learn check` da się użyć w skryptach i w CI projektów portfolio.
