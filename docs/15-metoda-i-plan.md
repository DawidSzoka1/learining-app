# Metoda nauki i plan do czerwca 2028

Ten dokument uzasadnia, **jak** platforma uczy i **dlaczego** plan (`content/plan.yaml`) wygląda tak, jak wygląda.
Zastępuje założenia czasowe z `10-plan-nauki-24m.md`, `12-cele-2027.md` i `13-cele-2028.md` tam, gdzie się różnią
(patrz sekcja 4).

## 1. Co mówią badania i co z tego wynika dla aplikacji

| Zasada | Dowód | Jak jest wdrożona |
|---|---|---|
| **Przywoływanie z pamięci** (testowanie się) daje trwalszą wiedzę niż ponowne czytanie | Roediger, Karpicke 2006, *Psychological Science* 17(3); Dunlosky i in. 2013, *PSPI* 14(1): „high utility” | Każda lekcja kończy się pytaniami; teoria trafia do powtórek jako pytania, nie notatki |
| **Rozłożenie w czasie** zamiast nauki „na raz” | Cepeda i in. 2006, *Psychological Bulletin* 132(3); Dunlosky 2013: „high utility” | Powtórki FSRS (cel: 90% zapamiętania), zadania wracają do powtórki po 3 i 7 dniach |
| **Przeplatanie** typów problemów uczy rozpoznawać, *który* sposób zastosować | Rohrer, Taylor 2007, *Instructional Science* 35 | Projekty łączące algorytmy bez nazwy techniki; powtórki z różnych modułów mieszane w jednej kolejce |
| **Celowa praktyka**: zadania tuż nad poziomem, z natychmiastową informacją zwrotną | Ericsson, Krampe, Tesch-Römer 1993, *Psychological Review* 100(3) | Testy ukryte mówią od razu, *co* jest źle (wynik, czas czy pamięć); podpowiedzi stopniowane |
| **Wyjaśnianie** własnymi słowami | Dunlosky 2013: „moderate utility” (self-explanation) | Rytm: 2 min opowiedzenia rozwiązania po angielsku po każdym zadaniu |

Czego **nie** robimy, bo badania oceniają to nisko (Dunlosky 2013): podkreślanie, ponowne czytanie, streszczanie
jako główna metoda.

## 2. Podział telefon / komputer

- **Telefon**: krótkie lekcje teorii, quizy (w tym „jaka złożoność ma ten kod”), powtórki 5–15 min dziennie,
  odhaczanie planu, katalog kursów. Działa offline.
- **Komputer**: zadania z kodem (`learn task`), projekty łączące algorytmy, kursy praktyczne (Docker, Linux).

## 3. Proporcje w planie

Rozmowy w Big Tech (SWE, SRE, Production Engineering) to w praktyce: algorytmy i struktury danych na czas,
system design (od poziomu new grad w ograniczonym zakresie), rozmowa behawioralna, a dla ról SRE/DevOps także
Linux, sieci i debugowanie. Dlatego:

- **Algorytmy ~40%** czasu przez pierwsze 12 miesięcy (rdzeń 12 modułów do czerwca 2027, potem NeetCode 150),
  potem utrzymanie na czas.
- **Podstawy systemów i DevOps ~30%**: Linux, sieci, Docker, CI/CD, Kubernetes, chmura, observability.
  Rozłożone na cały 2027, nie upchnięte w 8 tygodni.
- **Projekty ~20%**: projekty łączące algorytmy co kilka tygodni + 2–3 projekty portfolio.
- **Rozmowy ~10%**, rosnące do większości czasu w 2028: STAR, rozmowy próbne, system design.

Sesje egzaminacyjne (styczeń/luty, czerwiec) są oznaczone jako miesiące „lekkie”: tylko powtórki
i pojedyncze zadania, żeby plan był realny obok studiów.

## 4. Rozstrzygnięte niespójności starych dokumentów

| Temat | Było | Jest teraz |
|---|---|---|
| Koniec planu | grudzień 2028 (24 mies. od maja 2027) | **30 czerwca 2028** (koniec magisterki) |
| Start budowy platformy | maj 2027 | **grudzień 2026**: wersja statyczna (ADR-0009) od razu |
| Docker / K8s / Kafka | 8 tygodni intensywnie | rozłożone na 2027 (Docker maj, CI/CD lipiec, K8s sierpień, chmura wrzesień); Kafka tylko w ramach system design |
| Liczba zadań | 60/150 vs 95/185 | 72 zadania z modułów (do 06.2027) + NeetCode 150 (do 12.2027) + Grind 75 na czas (2028) |
| Staż | lato 2027 vs lato 2028 | **oba**: aplikacje na staż lato 2027 w kwietniu 2027 (szansa mniejsza), główny cel to rekrutacje jesienią 2027 na staże/new grad 2028 |
| Płatne kursy (Udemy) | w planie | **usunięte**; tylko darmowe źródła, katalog w aplikacji (zakładka Kursy) ze sprawdzonymi warunkami certyfikatów |

## 5. Weryfikacja treści

Każda treść przechodzi `learn content validate` (zasady w `16-pisanie-tresci.md`): rozwiązanie wzorcowe przechodzi
testy jawne i ukryte, szablon je oblewa, wolne rozwiązanie oblewa testy wydajności, a kod w pytaniach „co wypisze”
jest uruchamiany. Linki do kursów są sprawdzone ręcznie z datą weryfikacji w `content/courses.yaml`.
