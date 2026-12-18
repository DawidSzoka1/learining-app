# ADR-0002: Treść jako kod (Markdown + YAML w git) z walidatorem

**Status:** przyjęty

## Kontekst
Treść będzie pisana ręcznie i generowana przez LLM (Claude w repo, Ollama lokalnie). Generowana treść bywa
błędna: zła odpowiedź w quizie, rozwiązanie niespełniające testów, zadanie rozwiązane już w starterze.

## Decyzja
- Treść w katalogu `content/` w git, w formacie z [04-format-tresci.md](../04-format-tresci.md).
- Pydantic v2 jako jedyne źródło schematu; JSON Schema i typy TS generowane z niego.
- Walidator semantyczny (graf prerekwizytów, unikalne id, rozwiązania przechodzą testy w sandboxie,
  `check.py` nie zalicza czystego środowiska) w pre-commit i w CI; import do bazy tylko po walidacji.
- Baza trzyma snapshot treści z `git_sha`; postęp wiąże się ze stałymi `id`.

## Konsekwencje
- ✅ historia zmian, przegląd w PR, łatwe generowanie przez LLM, odtwarzalność.
- ✅ błędna lekcja nigdy nie trafi do nauki.
- ❌ brak edytora treści w UI. To świadome: edytuje się w IDE z podpowiedziami ze schematu.

## Odrzucone
- **CMS w bazie (edycja przez admin Django):** brak historii i przeglądu, trudno generować LLM-em.
- **Notion/Obsidian jako źródło:** brak schematu i walidacji, zależność od zewnętrznego narzędzia.
