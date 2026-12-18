---
id: sd01-podstawy-skalowania.l01
title: "Latencja, przepustowość i szacowanie obciążenia"
estimated_minutes: 40
objectives:
  - "Odróżniam latencję od przepustowości i wiem, dlaczego mierzy się percentyle, a nie średnią"
  - "Znam rzędy wielkości czasów: pamięć, SSD, sieć w centrum danych, sieć między kontynentami"
  - "Umiem w minutę oszacować liczbę zapytań na sekundę i rozmiar danych"
  - "Wiem, kiedy szacowanie na rozmowie ma sens, a kiedy jest stratą czasu"
sources:
  - title: "System Design Primer: latency vs throughput, appendix"
    url: "https://github.com/donnemartin/system-design-primer"
    kind: article
  - title: "Peter Norvig: Teach Yourself Programming in Ten Years (tabela czasów operacji)"
    url: "https://norvig.com/21-days.html"
    kind: article
  - title: "Latency Numbers Every Programmer Should Know (zestawienie liczb Jeffa Deana)"
    url: "https://gist.github.com/jboner/2841832"
    kind: article
  - title: "Google SRE Book, rozdz. 4: Service Level Objectives"
    url: "https://sre.google/sre-book/service-level-objectives/"
    kind: book
  - title: "Hello Interview: Delivery Framework"
    url: "https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery"
    kind: article
---
## Co znaczy „system się skaluje”
Aplikacja Django na jednym serwerze z jedną bazą obsłuży sporo ruchu. Problem zaczyna się, gdy ruch rośnie
dziesięć albo sto razy. **System design** (projektowanie systemów) to umiejętność odpowiedzi na pytanie:
co pęknie jako pierwsze i co wtedy zrobić.

System jest **skalowalny** (scalable), gdy po dołożeniu zasobów (serwerów, pamięci, dysków) obsługuje
proporcjonalnie większy ruch. Jeśli podwajasz liczbę serwerów, a obsługujesz tylko 10% więcej zapytań, to gdzieś
jest wąskie gardło (bottleneck), zwykle jeden wspólny zasób: baza danych, blokada, pojedyncza kolejka.

Żeby o tym rozmawiać, potrzebujesz dwóch miar i kilku liczb w głowie. O tym jest ta lekcja.

## Latencja a przepustowość
- **Latencja** (latency) to czas wykonania jednej operacji, np. „odpowiedź na zapytanie HTTP zajęła 120 ms”.
- **Przepustowość** (throughput) to liczba operacji w jednostce czasu, np. „serwer obsługuje 2000 zapytań
  na sekundę”. Skrót QPS (queries per second) albo RPS (requests per second) znaczy to samo.

To nie są te same rzeczy. Autostrada z ograniczeniem do 60 km/h i ośmioma pasami ma dużą przepustowość i słabą
latencję. Jednopasmowa droga bez ograniczeń ma dobrą latencję, dopóki jest pusta.

Te miary wpływają na siebie. Gdy serwer zbliża się do granicy przepustowości, zapytania zaczynają czekać
w kolejce i latencja rośnie, często gwałtownie. Dlatego celem jest zwykle **największa przepustowość przy
latencji, którą da się zaakceptować**, a nie rekord w jednej z miar.

:::quiz_single{id=lat-vs-thr}
question: "Serwis odpowiada średnio w 50 ms i obsługuje 400 zapytań na sekundę. Po zmianie w kodzie odpowiada w 80 ms, ale obsługuje 1500 zapytań na sekundę (przetwarza zapytania paczkami). Co się stało?"
options:
  - {text: "Przepustowość wzrosła, latencja się pogorszyła", correct: true}
  - {text: "Latencja się poprawiła, przepustowość spadła", correct: false, why: "Odwrotnie: czas jednej odpowiedzi wzrósł z 50 do 80 ms, a liczba zapytań na sekundę wzrosła."}
  - {text: "Obie miary się poprawiły, bo serwis obsługuje więcej ruchu", correct: false, why: "Pojedynczy użytkownik czeka teraz dłużej. Więcej ruchu to przepustowość, nie latencja."}
explanation: "Przetwarzanie paczkami (batching) to typowy kompromis: każda operacja czeka na zebranie paczki, ale system jako całość robi więcej pracy na sekundę."
:::

## Percentyle zamiast średniej
Średnia latencja ukrywa to, co boli użytkowników. Książka Google o SRE podaje przykład: typowe zapytanie trwa
około 50 ms, ale 5% zapytań jest 20 razy wolniejszych. Średnia wygląda wtedy przyzwoicie, a co dwudziesty
użytkownik czeka sekundę.

Dlatego latencję opisuje się **percentylami**:
- **p50** (mediana): połowa zapytań jest szybsza. Pokazuje typowy przypadek.
- **p99**: 99% zapytań jest szybszych, czyli 1 na 100 jest wolniejsze. Pokazuje „ogon” rozkładu (tail latency).
- **p99.9**: 1 na 1000 jest wolniejsze.

Dlaczego ogon jest ważny: jedna strona często wymaga wielu zapytań do backendu. Jeśli strona robi 100 zapytań,
a każde z nich ma 1% szans na bycie wolnym, to szansa, że **żadne** nie będzie wolne, wynosi 0,99 do potęgi 100,
czyli około 37%. Większość wyświetleń strony trafi na co najmniej jedno wolne zapytanie.

Na rozmowie mów więc „p99 poniżej 200 ms”, a nie „średnio 200 ms”.

:::code_output{id=ogon}
question: "Strona wykonuje 100 niezależnych zapytań. Każde ma 1% szans, że będzie wolne. Co wypisze kod?"
code: |
  p_szybkie = 0.99 ** 100
  print(round(p_szybkie * 100))
answer: "37"
distractors: ["99", "1", "63"]
why: "0,99 do potęgi 100 to około 0,366. Tylko około 37% wyświetleń strony nie trafi na ani jedno wolne zapytanie, więc około 63% trafi na co najmniej jedno."
:::

:::true_false{id=srednia}
statement: "Jeśli średnia latencja serwisu się nie zmieniła, to użytkownicy na pewno nie odczuli pogorszenia."
answer: false
why: "Średnia może stać w miejscu, gdy większość zapytań lekko przyspieszy, a kilka procent mocno zwolni. Dlatego monitoruje się percentyle, np. p99."
:::

## Liczby, które warto znać
Poniższa tabela pochodzi z zestawienia Jeffa Deana z Google, spopularyzowanego przez Petera Norviga. Liczby mają
ponad dziesięć lat i zależą od sprzętu. **Traktuj je jako rzędy wielkości, nie jako dokładne pomiary.** Ważne są
proporcje między wierszami.

| Operacja | Rząd wielkości |
|---|---|
| Odczyt z pamięci RAM | 100 ns |
| Losowy odczyt 4 KB z SSD | 150 µs |
| Zapytanie i odpowiedź w jednym centrum danych | 0,5 ms |
| Sekwencyjny odczyt 1 MB z SSD | 1 ms |
| Przesunięcie głowicy dysku talerzowego (seek) | 10 ms |
| Pakiet z Kalifornii do Holandii i z powrotem | 150 ms |

Jednostki: 1 ms = 1000 µs, 1 µs = 1000 ns.

Wnioski, które wykorzystasz w każdym projekcie:
1. **Pamięć jest o rzędy wielkości szybsza niż dysk i sieć.** Stąd bierze się cache.
2. **Zapytanie sieciowe w centrum danych kosztuje ułamek milisekundy.** Sto takich zapytań jedno po drugim
   to już dziesiątki milisekund, więc unika się „gadatliwych” protokołów i pętli z zapytaniem w środku.
3. **Odległość geograficzna kosztuje setki milisekund.** Tego nie naprawi szybszy serwer; trzeba przenieść
   dane bliżej użytkownika (CDN, regiony).

:::order{id=rzedy}
question: "Ułóż operacje od najszybszej do najwolniejszej (rzędy wielkości)."
steps:
  - "Odczyt z pamięci RAM"
  - "Losowy odczyt z SSD"
  - "Zapytanie i odpowiedź w jednym centrum danych"
  - "Przesunięcie głowicy dysku talerzowego"
  - "Pakiet między kontynentami tam i z powrotem"
explanation: "Rzędy z tabeli: RAM około 100 ns, losowy odczyt z SSD około 150 µs, zapytanie w centrum danych około 0,5 ms, seek dysku talerzowego około 10 ms, pakiet Kalifornia–Holandia–Kalifornia około 150 ms."
:::

:::quiz_single{id=n-plus-1}
question: "Widok pobiera listę 200 zamówień, a potem dla każdego osobnym zapytaniem do bazy pobiera klienta. Baza stoi w tym samym centrum danych. Ile czasu zajmie sama sieć, licząc rzędami wielkości z tabeli?"
options:
  - {text: "Około 100 ms, bo 200 zapytań po około 0,5 ms każde", correct: true}
  - {text: "Około 0,5 ms, bo wszystko dzieje się w jednym centrum danych", correct: false, why: "0,5 ms to koszt jednego zapytania. Zapytania wykonywane jedno po drugim sumują się."}
  - {text: "Około 30 sekund, bo każde zapytanie to 150 ms", correct: false, why: "150 ms to pakiet między kontynentami. W jednym centrum danych zapytanie i odpowiedź to około 0,5 ms."}
explanation: "To klasyczny problem N+1 zapytań. Do samej sieci dochodzi jeszcze czas pracy bazy. Rozwiązanie: jedno zapytanie z JOIN albo pobranie wszystkich klientów naraz (w Django `select_related` lub `prefetch_related`)."
:::

## Jednostki i liczby do szacowania
Do szybkich rachunków wystarczy kilka faktów:

- **Doba ma 86 400 sekund.** Do szacowania zaokrąglaj do 100 000 (10 do potęgi 5). Błąd rzędu 15% nie zmienia
  projektu.
- Milion zapytań dziennie to około 12 zapytań na sekundę (1 000 000 / 86 400).
- 1 KB to tysiąc bajtów, 1 MB to milion, 1 GB to miliard, 1 TB to bilion (10 do potęgi 12).
- Jeden znak ASCII to 1 bajt. Identyfikator liczbowy to zwykle 8 bajtów. UUID to 16 bajtów w postaci binarnej.

:::cloze{id=doba}
text: "Doba ma {{c1::86400}} sekund. Milion zapytań dziennie to w przybliżeniu {{c2::12}} zapytań na sekundę."
accept: {c1: ["86 400", "86,4 tys.", "86.4k"], c2: ["11", "11,6", "11.6", "około 12", "10"]}
explanation: "1 000 000 / 86 400 = 11,57. Do szacowania wystarczy „około 10”."
:::

## Szacowanie krok po kroku
Technika nazywa się **back of the envelope**, czyli rachunek „na odwrocie koperty”. Celem jest rząd wielkości,
który podpowie decyzję projektową, a nie dokładny wynik.

Przykład: serwis z krótkimi wpisami tekstowymi.

**Założenia (zawsze wypowiedz je na głos):** 10 mln aktywnych użytkowników dziennie (DAU, daily active users),
każdy czyta 20 wpisów i pisze średnio 0,2 wpisu dziennie, wpis zajmuje około 1 KB razem z metadanymi.

**Odczyty:** 10 mln × 20 = 200 mln dziennie. 200 mln / 86 400 to około 2300 na sekundę.

**Zapisy:** 10 mln × 0,2 = 2 mln dziennie, czyli około 23 na sekundę.

**Szczyt:** ruch nie jest równy przez całą dobę. Przyjmij jawnie mnożnik, np. 3 razy średnia, i powiedz, że to
założenie. Dostajesz około 7000 odczytów na sekundę w szczycie.

**Dane:** 2 mln wpisów × 1 KB = 2 GB dziennie, czyli około 730 GB rocznie.

**Wnioski projektowe:** odczytów jest 100 razy więcej niż zapisów, więc warto zoptymalizować odczyt (cache,
repliki do odczytu). Niecały terabajt rocznie mieści się w jednej bazie, więc dzielenie danych między serwery
(sharding) nie jest potrzebne na start.

:::code_output{id=qps}
question: "Co wypisze kod liczący średnią liczbę odczytów na sekundę?"
code: |
  dau = 10_000_000
  odczyty_dziennie = dau * 20
  print(odczyty_dziennie // 86_400)
answer: "2314"
distractors: ["200", "23148", "8333"]
why: "200 000 000 // 86 400 = 2314. Na rozmowie powiesz „około 2000 na sekundę” i to w zupełności wystarczy."
:::

:::quiz_single{id=dane}
question: "Serwis przyjmuje 500 zdjęć na sekundę, średnio po 2 MB. Ile danych przybywa dziennie (rząd wielkości)?"
options:
  - {text: "Około 86 TB", correct: true}
  - {text: "Około 86 GB", correct: false, why: "500 × 2 MB = 1 GB na sekundę. Razy 86 400 sekund daje 86 400 GB, czyli około 86 TB."}
  - {text: "Około 1 TB", correct: false, why: "1 GB przybywa co sekundę, więc 1 TB zbierze się już po około 17 minutach."}
explanation: "Taki wynik od razu mówi, że zdjęcia nie trafią do bazy relacyjnej, tylko do magazynu obiektów (object storage, np. S3), a w bazie zostaną same metadane."
:::

## Kiedy liczyć, a kiedy nie
Częsty błąd na rozmowie: kandydat przez pięć minut mnoży liczby, a potem rysuje dokładnie ten sam projekt, który
narysowałby bez nich. Poradnik Hello Interview mówi wprost, że szacowanie pojemności jest często zbędne
i że warto liczyć tylko wtedy, gdy wynik zmieni projekt.

Licz, gdy odpowiedź rozstrzyga decyzję:
- Czy dane zmieszczą się na jednym serwerze, czy potrzebny jest sharding?
- Czy zapisów jest tyle, że jedna baza ich nie przyjmie?
- Jaki jest stosunek odczytów do zapisów (czy cache ma sens)?
- Czy pliki są na tyle duże, że potrzebny jest magazyn obiektów i CDN?

Dobry zwyczaj: powiedz rekruterowi „policzę to, gdy będzie potrzebne do decyzji” i wróć do rachunku w momencie
wyboru bazy albo cache.

:::quiz_multi{id=kiedy-liczyc}
question: "W których sytuacjach szybki rachunek na rozmowie naprawdę pomaga?"
options:
  - {text: "Gdy trzeba zdecydować, czy dane zmieszczą się w jednej bazie", correct: true}
  - {text: "Gdy trzeba ocenić, czy odczytów jest wielokrotnie więcej niż zapisów", correct: true}
  - {text: "Zawsze na początku, żeby pokazać, że umiem mnożyć", correct: false, why: "Rachunek, z którego nie wynika żadna decyzja, zabiera czas przeznaczony na projekt."}
  - {text: "Gdy rekruter wprost o to prosi", correct: true}
explanation: "Liczby są narzędziem do decyzji. Jeśli wynik niczego nie zmienia, pomiń go albo podaj jednym zdaniem."
:::

## Sprawdź się

:::quiz_single{id=waskie-gardlo}
question: "Podwoiłeś liczbę serwerów aplikacji, a serwis obsługuje tylko 5% więcej zapytań. Jaki wniosek jest najbardziej prawdopodobny?"
options:
  - {text: "Wąskim gardłem jest wspólny zasób, np. baza danych, a nie serwery aplikacji", correct: true}
  - {text: "Nowe serwery są wolniejsze od starych", correct: false, why: "Nawet wolniejsze serwery dołożyłyby więcej niż 5%, gdyby to one ograniczały system."}
  - {text: "Trzeba dołożyć jeszcze więcej serwerów aplikacji", correct: false, why: "Dokładanie zasobów w miejscu, które nie jest wąskim gardłem, niczego nie zmienia."}
explanation: "Skalowalność znaczy, że dołożone zasoby dają proporcjonalny wzrost. Gdy tak nie jest, szukaj wspólnego zasobu, do którego wszyscy stoją w kolejce."
:::

:::match{id=percentyle}
question: "Dopasuj miarę do tego, co pokazuje."
pairs:
  - {left: "p50", right: "typowy przypadek: połowa zapytań jest szybsza"}
  - {left: "p99", right: "ogon: 1 zapytanie na 100 jest wolniejsze"}
  - {left: "QPS", right: "przepustowość: liczba zapytań na sekundę"}
  - {left: "średnia", right: "miara, która potrafi ukryć wolne zapytania"}
explanation: "Percentyle opisują latencję (p50 typowy przypadek, p99 ogon), a QPS przepustowość. Średnia miesza szybkie i wolne zapytania, więc kilka procent bardzo wolnych może zginąć w wyniku."
:::

:::quiz_single{id=geografia}
question: "Użytkownicy z Polski łączą się z serwerem w Kalifornii i narzekają, że każda akcja trwa co najmniej 150 ms. Co pomoże najbardziej?"
options:
  - {text: "Przeniesienie serwera lub kopii danych bliżej użytkowników (region w Europie, CDN)", correct: true}
  - {text: "Mocniejszy procesor w serwerze w Kalifornii", correct: false, why: "Czas przelotu pakietu między kontynentami nie zależy od procesora serwera."}
  - {text: "Dodanie indeksu w bazie danych", correct: false, why: "Indeks skraca pracę bazy, ale 150 ms to sama podróż pakietu tam i z powrotem."}
explanation: "Pakiet między Kalifornią a Europą i z powrotem to rząd 150 ms. Jedynym sposobem jest skrócenie drogi."
:::

:::true_false{id=szczyt}
statement: "Jeśli serwis ma średnio 2000 zapytań na sekundę, to wystarczy zaplanować zasoby na 2000 zapytań na sekundę."
answer: false
why: "Ruch nie rozkłada się równo w ciągu doby. Planuje się na szczyt (peak), z zapasem. Mnożnik szczytu jest założeniem, które trzeba powiedzieć na głos albo odczytać z danych."
:::

:::flashcard{id=szacowanie-kroki}
front: "Kroki szybkiego szacowania obciążenia"
back: "Założenia na głos (użytkownicy dziennie, akcje na użytkownika, rozmiar rekordu) → operacje dziennie → podziel przez około 100 000, żeby dostać operacje na sekundę → pomnóż przez mnożnik szczytu → rozmiar danych dziennie i rocznie → wniosek projektowy."
:::
