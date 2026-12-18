# ADR-0004: PWA offline-first z logiem zdarzeń powtórek

**Status:** przyjęty

## Kontekst
Telefon ma działać codziennie 5–15 min, także bez sieci i gdy komputer jest wyłączony. Bez publikacji w sklepach.
Dwa urządzenia mogą oceniać te same karty.

## Decyzja
- Jedna aplikacja React jako **PWA** (vite-plugin-pwa), instalowana z przeglądarki.
- Na telefonie: **paczka offline** (elementy mobilne + stany kart na 14 dni) w IndexedDB (Dexie),
  harmonogram liczony lokalnie przez `ts-fsrs`.
- Synchronizacja przez **append-only log ocen** z UUID nadawanym na urządzeniu; serwer przelicza stan karty
  z pełnego logu (py-fsrs). Ustawienia: „ostatni zapis wygrywa”.
- Dostęp przez Tailscale (HTTPS `*.ts.net`) lub WireGuard + lokalne CA. Web Push przez VAPID, a zapasowo
  wydarzenie w kalendarzu telefonu (`.ics`).

## Konsekwencje
- ✅ brak konfliktów do ręcznego rozwiązywania; ponowne wysłanie jest bezpieczne (idempotencja).
- ✅ jeden kod na komputer i telefon.
- ❌ `ts-fsrs` i `py-fsrs` muszą mieć zgodne wersje i parametry. Test kontraktowy w CI porównuje wyniki obu
  bibliotek na tym samym logu.
- ❌ powiadomienia push tylko przy włączonym komputerze. Mitigacja: przypomnienie w kalendarzu.
- ❌ na iPhonie słabsza trwałość IndexedDB i ograniczony push (jeśli telefon to iPhone, zmienia się priorytet Anki).

## Odrzucone
- **Natywna aplikacja (Flutter/React Native) z APK:** dystrybucja i aktualizacje poza sklepem, drugi kod UI.
- **Synchronizacja „stanami” (ostatni stan karty wygrywa):** gubi powtórki z jednego z urządzeń.
