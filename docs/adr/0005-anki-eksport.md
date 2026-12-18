# ADR-0005: Anki tylko jako eksport, nie jako główna aplikacja mobilna

**Status:** przyjęty

## Kontekst
AnkiDroid jest dojrzały, działa offline i już go masz. Pytanie: czy zamiast własnej PWA używać Anki.

## Porównanie
| | Własna PWA | Eksport do AnkiDroid |
|---|---|---|
| Fiszki z FSRS | ✅ | ✅ (Anki ma FSRS wbudowany) |
| Quizy z wyborem, „co jest nie tak w YAML-u”, kolejność | ✅ natywnie | ⚠️ tylko jako fiszki z odpowiedzią na odwrocie |
| Postęp wraca do dashboardu i mastery | ✅ | ❌ (wymagałoby parsowania kolekcji Anki albo AnkiConnect na komputerze) |
| Działa offline | ✅ | ✅ |
| Praca przy budowie | duża | mała (genanki) |
| Ryzyko na iPhonie | wyższe | niższe (AnkiMobile, płatna) |

## Decyzja
Główną aplikacją jest PWA. Eksport `.apkg` (genanki) jest dostępny jako kopia zapasowa i alternatywa
w okresie przed ukończeniem PWA (etap 1). Postęp z Anki **nie** jest importowany.

## Konsekwencje
- ✅ jedno źródło prawdy o postępie, pełne mastery i prognozy.
- ✅ do czasu działającej PWA możesz uczyć się w AnkiDroid na wyeksportowanych taliach.
- ❌ podwójna nauka (Anki + PWA) zaburzy statystyki. Zalecenie: po starcie PWA używać Anki tylko awaryjnie.
