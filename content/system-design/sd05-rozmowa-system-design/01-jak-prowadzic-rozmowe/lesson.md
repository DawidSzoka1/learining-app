---
id: sd05-rozmowa-system-design.l01
title: "Jak prowadzić rozmowę system design"
estimated_minutes: 35
objectives:
  - "Wiem, co rekruter ocenia na rozmowie system design"
  - "Prowadzę rozmowę według stałego planu: wymagania, encje, API, projekt ogólny, pogłębienie"
  - "Odróżniam wymagania funkcjonalne od niefunkcjonalnych i umiem je skwantyfikować"
  - "Uzasadniam decyzje kompromisami i unikam typowych błędów"
sources:
  - title: "Hello Interview: System Design in a Hurry, Introduction"
    url: "https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction"
    kind: article
  - title: "Hello Interview: Delivery Framework"
    url: "https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery"
    kind: article
  - title: "System Design Primer: How to approach a system design interview question"
    url: "https://github.com/donnemartin/system-design-primer"
    kind: article
---
## Czym jest ta rozmowa
Dostajesz otwarte polecenie, np. „zaprojektuj skracacz linków” albo „zaprojektuj rate limiter”, i kilkadziesiąt
minut na rozmowę przy tablicy lub w narzędziu do rysowania. Nie ma jednej poprawnej odpowiedzi.
Rekruter ocenia, **jak dochodzisz do projektu**, a nie to, czy narysujesz konkretny schemat.

Poradnik Hello Interview wymienia cztery obszary oceny:
1. **Poruszanie się po problemie**: czy umiesz rozbić niedookreślone zadanie, ustalić priorytety i dojść do
   działającego rozwiązania.
2. **Projekt rozwiązania**: czy elementy do siebie pasują i czy wiesz, jak każdy z nich działa i się skaluje.
3. **Biegłość techniczna**: czy znasz współczesne technologie i sprawdzone wzorce.
4. **Komunikacja i współpraca**: czy jasno tłumaczysz i reagujesz na uwagi.

Ważne dla Ciebie: ten sam poradnik zaznacza, że większość rekrutacji na stanowiska dla początkujących
nie ma rozmowy system design, choć zdarzają się wyjątki, a od poziomu średniego rozmowy te są coraz częstsze.
Dla stażysty i juniora ta wiedza może się więc przydać raczej w pytaniach uzupełniających („a jak byś to
przeskalował?”) i w samej pracy niż w osobnej rundzie. Zawsze sprawdź w opisie procesu danej firmy, jakie
rundy Cię czekają. Od kandydata na niższym poziomie oczekuje się opanowania podstaw, a nie głębokich analiz każdego elementu.

## Plan rozmowy
Stały plan chroni przed chaosem i przed utknięciem w jednym szczególe. Poniżej plan z Hello Interview
z orientacyjnym czasem; traktuj minuty jako wskazówkę, nie regułę.

| Krok | Czas | Co robisz |
|---|---|---|
| 1. Wymagania | około 5 min | funkcjonalne (najwyżej 3 najważniejsze) i niefunkcjonalne |
| 2. Główne encje | około 2 min | lista obiektów, np. Użytkownik, Link |
| 3. API | około 5 min | endpointy: wejście i wyjście |
| 4. Projekt ogólny | 10–15 min | najprostszy schemat, który spełnia wymagania funkcjonalne |
| 5. Pogłębienie | około 10 min | wymagania niefunkcjonalne, wąskie gardła, awarie |

Dla systemów przetwarzających dane między krokami 3 i 4 dochodzi opcjonalnie opis przepływu danych.

Dwie zasady, które wynikają z tego planu:
- **Najpierw działa, potem się skaluje.** W kroku 4 rysujesz prosty system. Cache, kolejki i sharding
  dodajesz w kroku 5, gdy pokażesz, po co są potrzebne.
- **Zapisuj na tablicy.** Wymagania i API zapisane w rogu tablicy to lista kontrolna, do której wracasz
  na końcu: „czy projekt spełnia każdy punkt?”.

:::order{id=plan-rozmowy}
question: "Ułóż kroki rozmowy system design w zalecanej kolejności."
explanation: "Kolejność idzie od „co budujemy” przez „jak to wygląda z zewnątrz” do „jak to działa w środku i w skali”."
steps:
  - "Wymagania funkcjonalne i niefunkcjonalne"
  - "Główne encje"
  - "API"
  - "Projekt ogólny spełniający wymagania funkcjonalne"
  - "Pogłębienie: skala, wąskie gardła, awarie"
:::

## Wymagania funkcjonalne
**Wymagania funkcjonalne** mówią, **co** system robi. Najwygodniej zapisać je zdaniami „użytkownik może…”.

Dla skracacza linków:
- Użytkownik może podać długi adres i dostać krótki.
- Użytkownik, który otworzy krótki adres, zostaje przekierowany na długi.

Zadawaj pytania, bo polecenie jest celowo niedookreślone: „Czy linki wygasają?”, „Czy można wybrać własny
alias?”, „Czy potrzebne są statystyki kliknięć?”. Potem **zawęź zakres na głos**: „Skupię się na tworzeniu
i przekierowaniu, a statystyki zostawiam poza zakresem, chyba że to dla Ciebie ważne”. Hello Interview radzi
ograniczyć się do trzech najważniejszych funkcji. Projekt dziesięciu funkcji w jednej rozmowie będzie płytki.

:::quiz_single{id=zakres}
question: "Rekruter mówi: „Zaprojektuj komunikator”. Co robisz najpierw?"
options:
  - {text: "Pytam o zakres i proponuję 2–3 najważniejsze funkcje, np. wiadomości jeden do jednego i dostarczanie do odbiorcy offline", correct: true}
  - {text: "Rysuję load balancer, serwery i bazę, bo każdy system je ma", correct: false, why: "Bez wymagań nie wiesz, co te elementy mają robić. Rysowanie przed ustaleniem zakresu to najczęstszy błąd."}
  - {text: "Wymieniam wszystkie funkcje WhatsAppa, żeby pokazać, że znam produkt", correct: false, why: "Nie zdążysz zaprojektować wszystkiego. Rekruter ocenia umiejętność ustalania priorytetów."}
  - {text: "Zaczynam od obliczenia liczby serwerów", correct: false, why: "Nie wiadomo jeszcze, co system ma robić ani dla ilu użytkowników."}
:::

## Wymagania niefunkcjonalne
**Wymagania niefunkcjonalne** mówią, **jak dobrze** system ma działać: skala, latencja, dostępność, trwałość
danych, spójność. To one decydują o architekturze.

Zasada: **podawaj liczby i kontekst**, nie przymiotniki.
- Słabo: „system ma być szybki i skalowalny”.
- Dobrze: „przekierowanie w p99 poniżej 100 ms; 100 mln nowych linków miesięcznie; odczytów około 100 razy
  więcej niż zapisów”.

Pytania, które pomagają je znaleźć:
- Ilu użytkowników i ile operacji dziennie? Jaki stosunek odczytów do zapisów?
- Jaka latencja jest akceptowalna dla najważniejszej operacji?
- Co jest gorsze: chwilowa niedostępność czy nieaktualne albo błędne dane? (To pytanie o kompromis
  z twierdzenia CAP, zadane językiem produktu.)
- Czy dane mogą zginąć? Jak długo je trzymamy?

Wybierz kilka wymagań, które są **szczególne dla tego systemu**. Dla skracacza: bardzo szybki odczyt i wysoka
dostępność przekierowań. Dla systemu rezerwacji: poprawność, czyli brak podwójnych rezerwacji.

Szacowanie liczb (moduł o podstawach skalowania) rób wtedy, gdy wynik wpłynie na projekt.

:::match{id=wymagania}
question: "Dopasuj wymaganie do rodzaju."
explanation: "Funkcjonalne: co system robi. Niefunkcjonalne: jak dobrze to robi (liczby, gwarancje)."
pairs:
  - {left: "Użytkownik może skrócić link", right: "funkcjonalne"}
  - {left: "Przekierowanie w p99 poniżej 100 ms", right: "niefunkcjonalne: latencja"}
  - {left: "Serwis działa mimo awarii jednej serwerowni", right: "niefunkcjonalne: dostępność"}
  - {left: "To samo miejsce nie może być sprzedane dwa razy", right: "niefunkcjonalne: spójność"}
:::

:::quiz_single{id=liczby}
question: "Które wymaganie niefunkcjonalne jest sformułowane najlepiej?"
options:
  - {text: "Wyszukiwanie zwraca wyniki w p99 poniżej 300 ms przy 5000 zapytań na sekundę w szczycie", correct: true}
  - {text: "System powinien być wydajny", correct: false, why: "Nie da się sprawdzić, czy projekt to spełnia. Brak liczby i operacji, której dotyczy."}
  - {text: "System powinien skalować się w nieskończoność", correct: false, why: "Żaden system tego nie spełnia, a wymaganie nie pomaga podjąć żadnej decyzji."}
  - {text: "Użytkownik może wyszukiwać produkty", correct: false, why: "To wymaganie funkcjonalne."}
:::

## Encje i API
**Encje** to główne obiekty systemu. Na początku wystarczy lista nazw: Użytkownik, Link. Pola dopiszesz,
gdy będą potrzebne przy konkretnym endpoincie.

**API** to umowa między systemem a klientami. Domyślnie wybierz REST: zasoby w liczbie mnogiej, czasowniki HTTP.

```
POST /urls
  { "long_url": "https://example.com/bardzo/dlugi/adres" }
  -> 201 { "short_url": "https://sho.rt/abc1234" }

GET /{short_code}
  -> przekierowanie na długi adres
```

Wskazówki:
- Każde wymaganie funkcjonalne powinno mieć swój endpoint. Jeśli nie ma, czegoś brakuje.
- Tożsamość użytkownika bierz z tokenu uwierzytelniającego, a nie z pola w zapytaniu. Pole `user_id`
  w treści zapytania pozwalałoby podszyć się pod kogoś innego.
- Nie projektuj każdego pola. Pięć minut na API to czas na dwa lub trzy endpointy.

:::true_false{id=user-id}
statement: "W API dobrze jest przyjmować `user_id` aktualnego użytkownika jako pole w treści zapytania, bo serwer wie wtedy, kto je wysłał."
answer: false
why: "Klient mógłby wpisać cudzy identyfikator. Tożsamość powinna pochodzić z tokenu uwierzytelniającego, który serwer weryfikuje."
:::

## Projekt ogólny: zacznij prosto
Rysuj elementy po kolei, idąc wzdłuż API. Dla każdego endpointu powiedz, co się dzieje od zapytania
do odpowiedzi: „klient wysyła POST do serwera aplikacji, serwer generuje kod, zapisuje parę do bazy,
zwraca krótki adres”.

Na tym etapie wystarczą: klient, serwer aplikacji, baza danych. Hello Interview ostrzega, że kandydaci często
zbyt wcześnie dokładają złożoność. Jeśli widzisz problem ze skalą, **powiedz to i zanotuj**: „ten odczyt
będzie gorący, wrócę do niego w pogłębieniu”. Pokazujesz, że widzisz problem, i nie gubisz wątku.

Przy każdym elemencie umiej odpowiedzieć na pytanie „po co on tu jest?”. Element, którego obecności nie
potrafisz uzasadnić wymaganiem, obniża ocenę, zamiast ją podnosić.

:::quiz_single{id=zlozonosc}
question: "W dziesiątej minucie rozmowy kandydat ma na tablicy: CDN, trzy load balancery, Kafkę, Redisa, bazę podzieloną na shardy i sześć mikroserwisów, ale nie umie powiedzieć, jak wygląda zapisanie jednego linku. Jaki jest główny problem?"
options:
  - {text: "Złożoność pojawiła się przed działającym podstawowym przepływem i bez uzasadnienia wymaganiami", correct: true}
  - {text: "Brakuje jeszcze kilku technologii, np. wyszukiwarki pełnotekstowej", correct: false, why: "Więcej elementów pogłębi problem. Liczy się to, czy elementy są potrzebne i czy kandydat wie, jak działają."}
  - {text: "Kandydat powinien był użyć innego brokera niż Kafka", correct: false, why: "Wybór konkretnego narzędzia jest drugorzędny wobec braku podstawowego przepływu."}
explanation: "Najpierw prosty system, który spełnia wymagania funkcjonalne. Każdy kolejny element dodajesz jako odpowiedź na nazwany problem."
:::

## Pogłębienie i kompromisy
Teraz wracasz do wymagań niefunkcjonalnych i po kolei pokazujesz, jak projekt je spełnia:
- „Odczytów jest 100 razy więcej niż zapisów, więc dodaję cache przed bazą. Strategia cache-aside, TTL godzina.”
- „Serwery aplikacji są bezstanowe, więc stawiam ich kilka za load balancerem.”
- „Co, jeśli cache padnie? Baza musi przez chwilę przyjąć cały ruch, więc…”

Tu rekruter najczęściej sam wskazuje temat: „a co, jeśli ten serwer padnie?”, „a jak wygenerujesz unikalne
kody na wielu serwerach?”. Idź za nim. Od kandydatów na wyższe poziomy oczekuje się, że sami wskażą słabe
punkty; od początkujących, że poradzą sobie z pytaniami pomocniczymi.

Każdą decyzję podawaj jako **kompromis** (trade-off): co zyskujesz, co tracisz i dlaczego w tym systemie
to się opłaca.
- Słabo: „użyję Redisa, bo jest szybki”.
- Dobrze: „dodaję cache, bo odczyt jest na ścieżce krytycznej i dane rzadko się zmieniają. Kosztem jest
  ryzyko nieaktualnych danych przez czas TTL, co tu jest akceptowalne, bo link po utworzeniu się nie zmienia”.

Nie wiesz czegoś? Powiedz to wprost i rozumuj na głos: „Nie znam szczegółów tego narzędzia, ale potrzebuję
magazynu, który robi X. Zakładam, że…”. Zmyślanie jest dużo gorsze niż uczciwe „nie wiem, ale spróbuję
to wyprowadzić”.

:::quiz_single{id=tradeoff}
question: "Która wypowiedź najlepiej uzasadnia decyzję projektową?"
options:
  - {text: "„Repliki do odczytu, bo odczytów jest 100 razy więcej niż zapisów; kosztem jest opóźnienie replikacji, więc własne dane użytkownik czyta z lidera”", correct: true}
  - {text: "„Użyję Cassandry, bo korzystają z niej duże firmy”", correct: false, why: "To nie jest argument związany z wymaganiami tego systemu."}
  - {text: "„Dodam sharding, żeby system był skalowalny”", correct: false, why: "Brak powodu (jaki limit został przekroczony?) i brak kosztu. Sharding jest drogi i wymaga uzasadnienia liczbami."}
explanation: "Dobre uzasadnienie ma trzy części: wymaganie, które je wywołuje, koszt decyzji i sposób ograniczenia tego kosztu."
:::

## Typowe błędy
1. **Rysowanie przed ustaleniem wymagań.** Projektujesz inny system niż ten, o który pytano.
2. **Zbyt szeroki zakres.** Dziesięć funkcji zaprojektowanych płytko zamiast trzech porządnie.
3. **Przymiotniki zamiast liczb.** „Szybki”, „skalowalny”, „niezawodny” bez żadnej wartości.
4. **Technologie zamiast rozumowania.** Nazwy narzędzi bez wyjaśnienia, po co są i co kosztują.
5. **Złożoność na zapas.** Sharding i mikroserwisy dla systemu, który mieści się na jednej maszynie.
6. **Milczenie.** Rekruter ocenia tok myślenia. Jeśli go nie słyszy, nie ma czego ocenić.
7. **Ignorowanie wskazówek.** Pytanie „czy na pewno?” to zwykle podpowiedź, że coś jest nie tak.
8. **Brak powrotu do wymagań.** Na końcu przejdź po liście i pokaż, że każdy punkt jest spełniony.

Jak ćwiczyć: weź zadanie (skracacz URL, rate limiter, czat, powiadomienia), ustaw stoper na 40 minut
i **mów na głos**, rysując na kartce. Potem porównaj z opracowaniem, np. z Hello Interview albo System Design
Primer. Dwie następne lekcje to takie przejścia krok po kroku.

## Sprawdź się

:::quiz_multi{id=co-oceniane}
question: "Co według poradnika Hello Interview ocenia rekruter na rozmowie system design?"
options:
  - {text: "Umiejętność rozbicia niedookreślonego problemu i ustalenia priorytetów", correct: true}
  - {text: "To, jak elementy projektu do siebie pasują i jak się skalują", correct: true}
  - {text: "Jasność tłumaczenia i reagowanie na uwagi", correct: true}
  - {text: "Liczbę wymienionych nazw technologii", correct: false, why: "Nazwy bez zrozumienia działają na niekorzyść. Liczy się, czy wiesz, po co dany element jest i jak działa."}
:::

:::true_false{id=jedna-odpowiedz}
statement: "Na rozmowie system design istnieje jeden poprawny schemat i zadaniem kandydata jest go odtworzyć."
answer: false
why: "Te same wymagania można spełnić na wiele sposobów. Oceniany jest proces: wymagania, uzasadnione decyzje, świadomość kompromisów i reagowanie na pytania."
:::

:::quiz_single{id=nie-wiem}
question: "Rekruter pyta o szczegół działania narzędzia, którego nie znasz. Co robisz?"
options:
  - {text: "Mówię, że nie znam szczegółów, i rozumuję na głos, czego potrzebuję od takiego elementu i jakie przyjmuję założenia", correct: true}
  - {text: "Odpowiadam pewnym tonem, zgadując szczegóły", correct: false, why: "Zmyślona odpowiedź podważa zaufanie do wszystkiego, co powiedziałeś wcześniej."}
  - {text: "Zmieniam temat na coś, co znam", correct: false, why: "Rekruter zauważy unik. Ignorowanie pytań to jeden z typowych błędów."}
:::

:::cloze{id=plan-cloze}
text: "Wymagania mówiące, co system robi, to wymagania {{c1::funkcjonalne}}. Wymagania mówiące, jak dobrze ma działać (skala, latencja, dostępność), to wymagania {{c2::niefunkcjonalne}}."
accept: {c1: ["funkcjonalne wymagania"], c2: ["pozafunkcjonalne", "nie-funkcjonalne"]}
explanation: "Funkcjonalne wyznaczają API i podstawowy przepływ. Niefunkcjonalne wyznaczają architekturę: cache, repliki, kolejki."
:::

:::flashcard{id=plan-flash}
front: "Plan rozmowy system design (5 kroków)"
back: "1) Wymagania: funkcjonalne (najwyżej 3) i niefunkcjonalne z liczbami. 2) Główne encje. 3) API. 4) Prosty projekt ogólny spełniający wymagania funkcjonalne. 5) Pogłębienie: wymagania niefunkcjonalne, wąskie gardła, awarie, kompromisy. Na końcu wróć do listy wymagań."
:::

:::flashcard{id=tradeoff-flash}
front: "Z czego składa się dobre uzasadnienie decyzji projektowej?"
back: "1) Wymaganie lub problem, który ją wywołuje. 2) Co zyskujesz. 3) Co tracisz (koszt, ryzyko). 4) Dlaczego w tym systemie ten koszt jest akceptowalny albo jak go ograniczasz."
:::
