# ADR-0001: Modularny monolit zamiast mikroserwisów

**Status:** przyjęty

## Kontekst
Jeden użytkownik, jeden komputer, budowa po godzinach równolegle z nauką. Niektóre części muszą być izolowane
(wykonywanie kodu, laby) albo działać długo (LLM, ocena).

## Decyzja
Jedna aplikacja Django podzielona na moduły (`content`, `learning`, `srs`, `sync`, `grading`, `labs`, `llm`,
`interview`, `planning`, `notify`, `accounts`) z regułami zależności pilnowanymi przez `import-linter`.
Osobne procesy tylko tam, gdzie wymusza to izolacja lub czas: worker Celery, sandboxy, VM labowa, Ollama.

## Konsekwencje
- ✅ jedna baza, jedna migracja, jeden deploy, transakcje bez sag; mało pracy operacyjnej.
- ✅ granice modułów pozwolą wydzielić usługę później (np. grading), jeśli będzie potrzeba.
- ❌ mniej „mikroserwisowej” praktyki. Rekompensata: etap 6 to wdrożenie platformy na k3s z Helm, ArgoCD
  i monitoringiem, czyli praktyka Platform Engineeringu na prawdziwym systemie.

## Odrzucone
- **Mikroserwisy** (osobne usługi treści, ocen, powtórek): koszt sieci, wersjonowania API i debugowania
  bez żadnej korzyści przy jednym użytkowniku.
