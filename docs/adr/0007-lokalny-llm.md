# ADR-0007: Lokalny LLM (Ollama) jako asystent oceny, nie jedyny sędzia

**Status:** przyjęty

## Kontekst
Budżet 0 zł wyklucza płatne API. RTX 5080 (16 GB) uniesie modele 8–14B w kwantyzacji 4-bitowej. Modele tej
wielkości mylą się częściej niż duże modele w chmurze, zwłaszcza w ocenie i po polsku.

## Decyzja
- Ollama w kontenerze z GPU, jeden model w VRAM naraz, zwalnianie po 10 min.
- Każda ocena: rubryka + odpowiedź wzorcowa + JSON Schema + **cytat-dowód weryfikowany programowo**,
  temperatura 0, podwójny przebieg przy wynikach granicznych, twarde reguły przed modelem.
- Wynik graniczny lub sporny przechodzi w samoocenę; spory zasilają zestaw `learn llm eval`.
- Fallback bez LLM dla każdej funkcji ([06-llm.md](../06-llm.md)).

## Konsekwencje
- ✅ 0 zł, prywatność, działa offline w domu.
- ✅ praca z GPU w kontenerze i ewaluacją modeli to dodatkowa umiejętność do CV.
- ❌ jakość oceny niższa niż w dużych modelach; dlatego LLM nie decyduje sam o zaliczeniu modułu
  (do odblokowania liczą się też quizy, testy i laby oceniane deterministycznie).
- ❌ LLM i gry/inne zadania GPU nie działają jednocześnie.

## Odrzucone
- **Płatne API (Claude, OpenAI):** wbrew budżetowi. Treść możesz natomiast generować z Claude w repo, tak jak teraz.
- **Brak LLM:** tracimy pytania otwarte, system design i symulacje rozmów, czyli to, co najtrudniej ćwiczyć samemu.
