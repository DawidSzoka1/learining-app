# 11. Ryzyka, ograniczenia, opcjonalne rozszerzenia

## 11.1 Ryzyka

| Ryzyko | Prawd. | Skutek | Jak ograniczamy |
|---|---|---|---|
| **Budowanie zamiast nauki** (platforma pochłania cały czas) | wysokie | duży | limit 1/3 czasu; „najpierw treść, potem funkcje”; etapy kończą się wersją używaną od razu; raport tygodniowy pokazuje proporcję czasu nauka/budowa |
| Zbyt ambitny cel 2-letni | średnie | duży | plan celuje w gotowość do rozmów, z pośrednimi krokami (pierwsza praca, firma-trampolina); prognoza 🟢/🟡/🔴 pokazuje opóźnienie wcześnie |
| Treść generowana przez LLM jest błędna | wysokie | średni | walidator (rozwiązania przechodzą testy, check nie zalicza czystego środowiska); fiszki z LLM do akceptacji; przycisk „zgłoś błąd w treści” |
| Ocena przez lokalny LLM jest niesprawiedliwa | średnie | średni | rubryki, cytaty-dowody, fallback, `learn llm eval`, LLM nie decyduje sam o odblokowaniu modułu |
| Docker Desktop / sterownik Blackwell blokują GPU w kontenerach | średnie | średni | etap 0 zaczyna się od tego; `learn doctor`; zapasowo Ollama na hoście (systemd) zamiast w kontenerze |
| Incus niedostępny w Pop!_OS 22.04 | średnie | mały | repozytorium Zabbly albo libvirt/QEMU; ewentualnie aktualizacja do 24.04 |
| Za mało RAM przy pracy z LLM + K8s + IDE | średnie | mały | profile compose, `OLLAMA_KEEP_ALIVE`, VM tylko na żądanie, model 8B zamiast 14B |
| Błędna konfiguracja sandboxa (ucieczka, sieć) | niskie | duży | testy bezpieczeństwa w CI (próba połączenia z siecią, zapis poza `/tmp`, fork bomb, odczyt `/etc/shadow` hosta); gVisor; brak montowania socketu Dockera do sandboxów |
| Utrata danych postępu | niskie | duży | restic codziennie + comiesięczny test odtworzenia (zadanie w planie); eksport JSON |
| Telefon traci dane offline (np. iPhone czyści IndexedDB) | niskie (Android) | mały | paczka krótka (14 dni), outbox wysyłany przy każdym połączeniu, eksport do Anki jako zapas |
| Komputer wyłączony: brak sync i push | wysokie | mały | offline-first; przypomnienia w kalendarzu telefonu |
| Zmiana formatu repozytorium roadmap.sh | średnie | mały | parser z testami na fixture, czytelny błąd, mapowanie po id węzła |
| Koszty AWS przy prawdziwych zadaniach | niskie | średni | domyślnie LocalStack; AWS tylko po zaliczeniu lokalnie; AWS Budgets z alertem 1 USD; tagi + auto-destroy |
| Spadek motywacji / przerwy | wysokie | duży | stała pora, streak, krótkie sesje na telefonie, widoczny postęp względem celu, „tryb 20 minut” w złe dni |
| Bezpieczeństwo dostępu (token wycieknie) | niskie | średni | brak portów w internecie, tokeny odwoływalne, Tailscale ACL |

## 11.2 Ograniczenia (świadome)

- Jeden użytkownik: brak ról, multi-tenancy i rejestracji.
- Laby i pytania otwarte z LLM działają tylko na komputerze, telefon służy do powtórek.
- Pomiar złożoności algorytmu to tylko ostrzeżenie, a nie twarde kryterium (szum pomiaru w gVisor).
- Treść roadmap.sh nie trafia do publicznego repo (licencja), publikowane jest tylko mapowanie id → moduł.
- Ocena LLM po polsku jest słabsza niż po angielsku; dla pytań technicznych dopuszczalne odpowiedzi po angielsku.

## 11.3 Opcjonalne rozszerzenia (pomysły, nie w zakresie)

- Rozmowa głosowa z rekruterem: `whisper.cpp` (mowa → tekst) + `piper` (tekst → mowa), lokalnie na GPU.
- Runnery dla Bash (testy `bats`) i Go, gdy pojawią się w planie.
- Dashboard nauki w Grafanie (metryki postępu z Prometheusa) jako dodatkowe ćwiczenie observability.
- Import listy rozwiązanych zadań z LeetCode/NeetCode do statystyk.
- Śledzenie projektów portfolio przez GitHub API (status CI, aktywność) w dashboardzie.
- Tryb „mock on-call”: losowy break-fix o losowej porze w weekend, z mierzeniem czasu reakcji.
- Eksport notatek do Obsidiana.
- Generator nowych lekcji przez lokalny LLM z automatycznym przepuszczeniem przez walidator i kolejką akceptacji.
