# 8. Struktura repozytorium

Jedno repo (monorepo) z kodem platformy, treścią i infrastrukturą. Treść może się później wydzielić do
osobnego repo (git submodule), bez zmian w kodzie ([ADR-0002](adr/0002-content-as-code.md)).

```
learn-platform/
├── Makefile                      # make up | down | test | lint | content-validate | backup
├── docker-compose.yml            # profile: core, llm, lab, obs
├── docker-compose.override.yml   # tryb developerski (hot reload)
├── .env.example                  # bez sekretów; sekrety w .env (w .gitignore)
├── .pre-commit-config.yaml       # ruff, mypy, prettier, gitleaks, learn content validate
├── .github/workflows/
│   ├── ci.yml                    # testy backendu, frontendu, walidacja treści, build obrazów
│   └── content.yml               # walidacja treści + uruchomienie rozwiązań w sandboxie
├── docs/                         # ten projekt (architektura, ADR-y, plan)
│   └── adr/
├── backend/                      # Django (modularny monolit)
│   ├── pyproject.toml
│   ├── manage.py
│   ├── config/                   # settings, asgi, celery, urls
│   ├── learn/                    # pakiet aplikacji (nazwa „platform” kolidowałaby z modułem stdlib)
│   │   ├── content/              # modele treści, importer, walidator (Pydantic), roadmap.sh
│   │   ├── learning/             # próby, postęp, mastery, odblokowywanie
│   │   ├── srs/                  # FSRS (py-fsrs), kolejki, przeliczanie z logów
│   │   ├── sync/                 # bundle, push, kursory, kwarantanna
│   │   ├── grading/
│   │   │   ├── core.py           # interfejs Grader, rejestr, dispatcher
│   │   │   └── plugins/
│   │   │       ├── quiz/
│   │   │       ├── code_python/
│   │   │       ├── sql/
│   │   │       ├── devops_lab/
│   │   │       ├── llm_rubric/
│   │   │       └── github_check/
│   │   ├── labs/                 # klient Incus, cykl życia, WebSocket terminala
│   │   ├── llm/                  # klient Ollamy, prompty, schematy JSON, eval
│   │   ├── interview/
│   │   ├── planning/             # plan 24m, milestones, readiness, raporty, prognoza
│   │   ├── notify/               # Web Push, .ics
│   │   └── accounts/             # login, tokeny urządzeń, eksport/backup
│   └── tests/                    # pytest; test architektury (import-linter)
├── frontend/                     # React + TS + Vite + PWA
│   ├── package.json
│   ├── vite.config.ts            # vite-plugin-pwa
│   └── src/
│       ├── api/                  # klient wygenerowany z OpenAPI
│       ├── offline/              # Dexie, outbox, ts-fsrs, sync
│       ├── features/             # dashboard, lesson, quiz, code, lab, review, plan, interview
│       ├── components/           # edytor (CodeMirror), terminal (xterm.js), mermaid
│       └── sw.ts                 # Service Worker (cache, background sync, push)
├── cli/                          # pakiet `learn` (Typer)
│   ├── pyproject.toml
│   └── learn_cli/
├── runners/                      # obrazy sandboxów
│   ├── python/Dockerfile         # learn/python-runner + harness (testy, limity, złożoność)
│   └── sql/Dockerfile
├── labs/                         # VM labowa
│   ├── profiles/                 # linux-basic.yaml, docker.yaml, k8s.yaml, aws-local.yaml (Incus)
│   ├── build/                    # cloud-init i skrypty budujące snapshot clean
│   ├── agent/                    # lab-agent (Python)
│   └── cache/                    # registry pull-through, apt-cacher-ng (compose w sieci labowej)
├── content/                      # treść (format w docs/04-format-tresci.md)
│   ├── tracks.yaml
│   ├── python/ ...
│   ├── devops/ ...
│   ├── algorithms/ ...           # migracja z devopsLearning/algorytmy
│   ├── system-design/ ...
│   ├── interview/ ...            # scenariusze rozmów
│   ├── projects/ ...             # projekty portfolio
│   └── roadmap-map.yaml
├── schemas/                      # JSON Schema generowane z Pydantic (dla IDE i frontendu)
├── deploy/
│   ├── caddy/Caddyfile
│   ├── observability/            # prometheus.yml, dashboardy Grafany, loki
│   └── k8s/                      # etap 6: Helm chart platformy na k3s + ArgoCD
└── scripts/                      # backup.sh, restore.sh, migrate_old_materials.py
```
