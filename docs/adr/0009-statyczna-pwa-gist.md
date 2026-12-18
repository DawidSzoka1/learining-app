# ADR-0009: Statyczna PWA na GitHub Pages + synchronizacja przez prywatny Gist

Status: przyjęty (18.12.2026). Zmienia sposób dostarczania z ADR-0006 i ADR-0008 dla codziennej nauki;
ADR-0006/0007/0008 zostają jako opcjonalne rozszerzenia na później.

## Kontekst

- Budżet: 0 zł. Brak stałego serwera; domowy komputer nie jest włączony cały czas.
- Quizy i powtórki muszą działać z telefonu na uczelni, także bez internetu.
- Praktyka (zadania z kodem) odbywa się na komputerze, gdzie jest Python.
- Start nauki dziś (grudzień 2026), nie w maju 2027: liczy się działająca wersja w kilka dni, nie pełny stos.

## Decyzja

1. **Aplikacja na telefon** to statyczna PWA (React + Vite + vite-plugin-pwa) hostowana na **GitHub Pages**.
   Cała treść jest w jednym pliku `content.json`, budowanym z `content/` przez `learn content build`.
2. **Stan użytkownika** to dziennik zdarzeń (append-only) w IndexedDB telefonu. Harmonogram powtórek liczony
   lokalnie przez FSRS (`ts-fsrs`) z odtworzenia zdarzeń, więc nie ma konfliktów przy synchronizacji.
3. **Synchronizacja** (opcjonalna) przez prywatny GitHub Gist: plik `learn-events.json`, scalanie = suma
   zdarzeń po `id`. Token z samym zakresem `gist`.
4. **Ocena zadań** lokalnie w CLI `learn` (pytest + testy ukryte z wyrocznią, limitami czasu i pamięci).
   Testy ukryte są w repo; to platforma do samodzielnej nauki, nie egzamin, więc uczciwość jest po stronie ucznia.
5. **CI**: GitHub Actions uruchamia pełną walidację treści (wszystkie rozwiązania wzorcowe i ich testy) przed
   każdą publikacją. Błędna treść nie trafia na telefon.

## Konsekwencje

- Koszt 0 zł (GitHub Pages i Actions są darmowe dla repo publicznego; dla prywatnego Pages wymaga płatnego
  planu GitHub, ale GitHub Student Developer Pack daje GitHub Pro za darmo studentom).
- Brak backendu = brak kont, brak oceny przez LLM, brak labów w piaskownicy. Laby DevOps robi się lokalnie
  (Docker) i w darmowych środowiskach (Killercoda, SadServers).
- Token Gista jest w localStorage telefonu; ryzyko ograniczone, bo token ma tylko zakres `gist`.

## Odrzucone alternatywy

- **Django + Postgres na domowym serwerze z VPN** (ADR-0006/0008): wymaga stale włączonego komputera.
- **Darmowe hostingi z backendem** (Render, Fly, Supabase): limity i usypianie, dodatkowe konto i dane osobowe
  na zewnątrz, bez realnej korzyści dla jednej osoby.
- **Firebase/Firestore**: zależność od konta Google i SDK, logika synchronizacji i tak potrzebna.
