# learn-platform

Platforma do nauki do czerwca 2028: lekcje i quizy na telefonie, zadania z kodem i projekty na komputerze,
powtórki rozłożone w czasie (FSRS), plan miesięczny i katalog darmowych kursów z certyfikatami.
**Koszt: 0 zł**, nie potrzeba serwera ani włączonego komputera.

## Jak to działa

| Część | Gdzie | Co robi |
|---|---|---|
| Aplikacja (PWA) | telefon, GitHub Pages | lekcje, quizy, powtórki, plan, kursy; działa offline |
| `learn` (CLI) | komputer | zadania z kodem: testy jawne, ukryte (losowe, czas, pamięć), podpowiedzi |
| Gist (opcjonalnie) | GitHub | łączy postęp z telefonu i komputera |

Poradniki (są też w aplikacji, zakładka Więcej): [telefon](content/guides/instalacja-telefon.md),
[komputer](content/guides/praktyka-na-komputerze.md), [synchronizacja](content/guides/synchronizacja.md).

## Publikacja na GitHub Pages (raz)

1. Wypchnij repo na GitHub (gałąź `main`).
2. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
3. Każdy push na `main` uruchamia `.github/workflows/pages.yml`: pełna walidacja treści, build aplikacji, publikacja.
   Adres: `https://<login>.github.io/<repo>/`.

Pages dla **prywatnego** repo wymaga GitHub Pro, który studenci dostają za darmo w GitHub Education
(Student Developer Pack). Bez tego repo musi być publiczne.

## Praca nad treścią

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -e cli
learn content validate          # pełna walidacja (uruchamia rozwiązania i testy)
learn content build             # + zapisuje frontend/public/content.json
cd frontend && npm install && npm run dev
```

Zasady pisania i weryfikacji: [docs/16-pisanie-tresci.md](docs/16-pisanie-tresci.md).
Metoda i plan: [docs/15-metoda-i-plan.md](docs/15-metoda-i-plan.md). Decyzja o hostingu: [ADR-0009](docs/adr/0009-statyczna-pwa-gist.md).
Pełny stos (Django, laby, LLM) na później: [docs/README-pelny-stos.md](docs/README-pelny-stos.md).
