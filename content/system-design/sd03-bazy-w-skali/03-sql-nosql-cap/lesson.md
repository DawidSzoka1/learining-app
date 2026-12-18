---
id: sd03-bazy-w-skali.l03
title: "SQL a NoSQL, CAP i PACELC"
estimated_minutes: 45
objectives:
  - "Wybieram między bazą relacyjną a rodzinami NoSQL na podstawie wzorców dostępu do danych"
  - "Podaję precyzyjne definicje C, A i P z twierdzenia CAP i wiem, co twierdzenie naprawdę mówi"
  - "Wyjaśniam, dlaczego „wybierz 2 z 3” i etykiety CP/AP są mylące"
  - "Stosuję PACELC do opisania kompromisu między spójnością a latencją także bez awarii"
sources:
  - title: "Martin Kleppmann: Please stop calling databases CP or AP"
    url: "https://martin.kleppmann.com/2015/05/11/please-stop-calling-databases-cp-or-ap.html"
    kind: article
  - title: "Eric Brewer: CAP Twelve Years Later: How the Rules Have Changed"
    url: "https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed/"
    kind: article
  - title: "Daniel Abadi: Consistency Tradeoffs in Modern Distributed Database System Design (PACELC, PDF)"
    url: "https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf"
    kind: article
  - title: "Dynamo: Amazon's Highly Available Key-value Store, sekcja 4.5"
    url: "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"
    kind: article
---
## Bazy relacyjne
**Baza relacyjna** (SQL: PostgreSQL, MySQL) trzyma dane w tabelach o ustalonym schemacie i pozwala je
dowolnie łączyć zapytaniami.

Co dostajesz:
- **Elastyczne zapytania**: JOIN, agregacje, filtrowanie po dowolnej kolumnie. Nie musisz z góry znać
  wszystkich pytań, jakie zadasz danym.
- **Transakcje ACID**: kilka zmian wykonuje się w całości albo wcale, a baza pilnuje ograniczeń
  (klucze obce, unikalność).
- **Schemat**: baza odrzuca dane o złym kształcie.

Co jest trudne: skalowanie zapisów ponad jedną maszynę. JOIN i transakcje zakładają, że dane leżą razem.
Po podziale na shardy tracisz część tych zalet albo płacisz za nie latencją.

Rozsądna zasada na rozmowę i do pracy: **baza relacyjna jest wyborem domyślnym**. Od innego wyboru
oczekuje się uzasadnienia.

## Rodziny NoSQL
„NoSQL” to wspólna nazwa bardzo różnych baz. Cztery główne rodziny:

| Rodzina | Model danych | Typowe zastosowanie | Przykłady |
|---|---|---|---|
| Klucz-wartość | wartość pod kluczem | cache, sesje, koszyki | Redis, DynamoDB |
| Dokumentowa | dokumenty (np. JSON) o elastycznej strukturze | profile, katalogi produktów | MongoDB |
| Szerokokolumnowa | wiersze pogrupowane kluczem partycji | bardzo dużo zapisów, szeregi czasowe, zdarzenia | Cassandra, Bigtable |
| Grafowa | węzły i krawędzie | sieci powiązań, rekomendacje | Neo4j |

Skąd bierze się ich skalowalność: wiele z nich od początku zakłada podział danych między maszyny według klucza.
W zamian **ograniczają zapytania**. Szybko dostaniesz dane po kluczu partycji, ale dowolnego JOIN-a albo
filtrowania po dowolnym polu często nie ma lub jest kosztowne. Model danych projektuje się więc pod konkretne
zapytania, znane z góry.

Granice się zacierają. Wiele baz NoSQL ma dziś transakcje, a bazy relacyjne obsługują kolumny JSON.
Unikaj więc na rozmowie zdań typu „NoSQL nie ma transakcji” albo „NoSQL jest szybszy”. Szybkość zależy od
tego, czy zapytanie pasuje do modelu danych.

:::match{id=rodziny}
question: "Dopasuj potrzebę do najbardziej naturalnej rodziny baz."
explanation: "To punkty wyjścia, nie sztywne reguły. Liczy się to, jakie zapytania będą wykonywane najczęściej."
pairs:
  - {left: "Zamówienia, płatności i stany magazynu zmieniane razem w transakcji", right: "baza relacyjna"}
  - {left: "Sesja użytkownika odczytywana po identyfikatorze", right: "klucz-wartość"}
  - {left: "Miliardy zdarzeń z czujników, odczyt po urządzeniu i czasie", right: "szerokokolumnowa"}
  - {left: "Znajomi znajomych do trzeciego stopnia", right: "grafowa"}
:::

## Jak wybierać na rozmowie
Zamiast zaczynać od nazwy bazy, odpowiedz na pytania:

1. **Jakie zapytania będą najczęstsze?** Odczyt po kluczu, zakres, złożone filtry, JOIN?
2. **Czy potrzebne są transakcje obejmujące wiele rekordów?** Pieniądze, rezerwacje i stany magazynowe zwykle tak.
3. **Ile jest danych i zapisów?** Czy zmieszczą się na jednej maszynie z replikami?
4. **Jak bardzo aktualne muszą być odczyty?** Czy odczyt może zwrócić dane sprzed sekundy?

Przykład uzasadnienia: „Dane o użytkownikach i zamówieniach trzymam w PostgreSQL, bo potrzebuję transakcji
i złożonych zapytań, a kilkaset gigabajtów mieści się na jednej maszynie. Historię kliknięć, której są miliardy
i którą czytam tylko po użytkowniku i czasie, trzymam w bazie szerokokolumnowej”.

Jeden system często używa kilku baz naraz, każdej do tego, w czym jest dobra.

:::quiz_single{id=wybor-bazy}
question: "System rezerwacji miejsc w kinie: jedno miejsce nie może zostać sprzedane dwóm osobom, danych jest kilkadziesiąt gigabajtów. Jaki wybór i uzasadnienie są najlepsze?"
options:
  - {text: "Baza relacyjna: potrzebna jest transakcja i ograniczenie unikalności, a dane mieszczą się na jednej maszynie", correct: true}
  - {text: "Baza szerokokolumnowa, bo skaluje się lepiej", correct: false, why: "Skala nie jest tu problemem (dziesiątki gigabajtów), a wymaganiem krytycznym jest poprawność rezerwacji."}
  - {text: "Dowolna baza NoSQL, bo NoSQL jest szybszy", correct: false, why: "„Szybszy” nic nie znaczy bez podania zapytania. Tu liczy się gwarancja, że miejsce zostanie sprzedane raz."}
explanation: "Wybór bazy wynika z wymagań: tu z transakcji i unikalności. Rozmiar danych nie uzasadnia rozproszonej bazy."
:::

## Twierdzenie CAP: definicje
CAP dotyczy systemów, w których te same dane są na kilku węzłach połączonych siecią. Trzy litery mają
w twierdzeniu **wąskie, ścisłe znaczenia** (poniżej według opracowania Martina Kleppmanna):

- **C, spójność (consistency)** oznacza tu **linearyzowalność** (linearizability): system zachowuje się tak,
  jakby istniała jedna kopia danych. Jeśli zapis się zakończył, każdy odczyt rozpoczęty później zwraca tę
  wartość albo nowszą. To **nie** jest „C” z ACID.
- **A, dostępność (availability)** oznacza, że **każde** zapytanie odebrane przez **dowolny działający węzeł**
  kończy się odpowiedzią, która nie jest błędem. Nie wystarczy, że odpowiada większość węzłów albo „jakiś” węzeł.
- **P, odporność na podział (partition tolerance)** oznacza, że system działa w sieci, która może opóźniać
  i gubić wiadomości. **Podział sieci** (partition) to sytuacja, w której część węzłów nie może się
  porozumieć z resztą, choć same działają.

**Co mówi twierdzenie:** gdy dojdzie do podziału sieci, system nie może jednocześnie zagwarantować
linearyzowalności i dostępności w powyższym sensie. Węzeł odcięty od reszty ma dwie możliwości: odmówić
odpowiedzi (traci dostępność) albo odpowiedzieć na podstawie tego, co ma lokalnie (ryzykuje, że dane są
nieaktualne, czyli traci linearyzowalność).

:::quiz_single{id=cap-c}
question: "Co oznacza „C” w twierdzeniu CAP?"
options:
  - {text: "Linearyzowalność: system zachowuje się, jakby była jedna kopia danych, a odczyt po zakończonym zapisie widzi ten zapis", correct: true}
  - {text: "To samo co „C” w ACID: transakcja nie łamie ograniczeń integralności", correct: false, why: "To inne pojęcie o tej samej nazwie. W ACID chodzi o reguły poprawności danych, w CAP o to, co widzą odczyty w systemie z wieloma kopiami."}
  - {text: "Wszystkie repliki kiedyś zrównają się ze sobą", correct: false, why: "To spójność ostateczna (eventual consistency), gwarancja dużo słabsza od linearyzowalności."}
explanation: "Pomylenie tych trzech znaczeń słowa „spójność” to jeden z najczęstszych błędów na rozmowach."
:::

:::true_false{id=cap-a}
statement: "W sensie twierdzenia CAP system jest dostępny, jeśli podczas podziału sieci większość węzłów nadal obsługuje zapytania."
answer: false
why: "Definicja z twierdzenia wymaga, żeby każdy działający węzeł, który otrzymał zapytanie, zwrócił odpowiedź niebędącą błędem. System, w którym odcięta mniejszość odmawia obsługi, nie jest dostępny w sensie CAP, choć w praktyce może mieć bardzo wysoką dostępność."
:::

## CAP: czego twierdzenie nie mówi
Popularne streszczenie „wybierz 2 z 3” jest mylące z kilku powodów:

1. **P nie jest opcją do odrzucenia.** Sieć zawodzi niezależnie od Twojej woli. Wybór dotyczy tylko tego,
   co system robi **podczas** podziału: poświęca C czy A.
2. **Poza podziałem nie trzeba niczego poświęcać.** Eric Brewer, autor hipotezy CAP, pisze, że podziały są
   rzadkie i że nie ma powodu rezygnować z C lub A, gdy sieć działa.
3. **To nie jest wybór zero-jedynkowy ani jeden na cały system.** Według Brewera decyzja może zapadać wiele
   razy w tym samym systemie, z dużą szczegółowością: inaczej dla różnych operacji, danych czy użytkowników.
   Dostępność i spójność mają wiele poziomów pośrednich.
4. **Wiele prawdziwych systemów nie jest ani „CP”, ani „AP”** w ścisłym sensie. Przykład Kleppmanna:
   baza z jednym liderem i asynchronicznymi replikami. Klient odcięty od lidera nie może pisać, więc system
   nie jest dostępny w sensie CAP. A jeśli repliki obsługują odczyty, to odczyty nie są linearyzowalne.
   Taki system nie spełnia ani C, ani A z twierdzenia, choć jest w pełni użyteczny.
5. **Twierdzenie nic nie mówi o latencji** ani o innych awariach niż podział sieci.

Jak mówić na rozmowie: zamiast „to baza CP” powiedz, **co konkretnie dzieje się podczas podziału sieci**:
„węzły po stronie mniejszości odrzucają zapisy, więc nie zgubimy ani nie zdublujemy rezerwacji, ale część
użytkowników zobaczy błąd”. To pokazuje zrozumienie, a nie znajomość etykiety.

:::quiz_single{id=cap-2z3}
question: "Które zdanie najlepiej oddaje twierdzenie CAP?"
options:
  - {text: "Podczas podziału sieci system nie może jednocześnie gwarantować linearyzowalności i tego, że każdy działający węzeł odpowie", correct: true}
  - {text: "Każdy system rozproszony musi na stałe zrezygnować z jednej z trzech cech: C, A albo P", correct: false, why: "Z odporności na podział nie da się zrezygnować, a C i A można mieć jednocześnie, gdy sieć działa."}
  - {text: "Systemy dostępne nigdy nie są spójne", correct: false, why: "Gdy nie ma podziału sieci, system może być jednocześnie spójny i dostępny."}
  - {text: "Każda baza danych jest albo CP, albo AP", correct: false, why: "Wiele systemów nie spełnia ścisłych definicji ani C, ani A, np. baza z jednym liderem i asynchronicznymi replikami obsługującymi odczyty."}
:::

:::quiz_single{id=cap-scenariusz}
question: "System sprzedaży biletów ma dwa centra danych i oba przyjmują zamówienia. Łącze między nimi pada. Nie wolno sprzedać tego samego miejsca dwa razy. Czy oba centra mogą dalej samodzielnie sprzedawać wszystkie miejsca?"
options:
  - {text: "Nie: co najmniej jedno centrum musi odmawiać sprzedaży (zwracać błąd), czyli system poświęca dostępność dla spójności", correct: true}
  - {text: "Tak, każde centrum sprzedaje na podstawie lokalnych danych", correct: false, why: "Oba centra mogłyby wtedy sprzedać to samo miejsce. To wybór dostępności kosztem spójności, sprzeczny z wymaganiem."}
  - {text: "Tak, pod warunkiem że system używa bazy NoSQL", correct: false, why: "Twierdzenie dotyczy każdego systemu z wieloma kopiami danych, niezależnie od rodzaju bazy."}
explanation: "Wymaganie biznesowe rozstrzyga wybór. Dla koszyka zakupów odpowiedź mogłaby być odwrotna: lepiej przyjąć produkt do koszyka i później pogodzić wersje."
:::

## PACELC
CAP opisuje tylko zachowanie podczas podziału sieci, a podziały są rzadkie. Daniel Abadi zaproponował
rozszerzenie nazwane **PACELC**, które obejmuje też normalną pracę:

> Jeśli jest podział sieci (**P**), system wybiera między dostępnością a spójnością (**A** i **C**);
> w przeciwnym razie (**E**, else), gdy działa normalnie, wybiera między latencją a spójnością (**L** i **C**).

Skąd druga część: żeby odczyt był na pewno aktualny, system musi skoordynować kilka kopii, np. poczekać na
potwierdzenie od replik albo odpytać kilka z nich. Koordynacja kosztuje czas. Odpowiedź z najbliższej kopii
bez czekania jest szybsza, ale może być nieaktualna. Ten kompromis istnieje **zawsze**, także gdy sieć działa.

Już to znasz z lekcji o replikacji: replikacja synchroniczna (spójność, wyższa latencja zapisu)
a asynchroniczna (niższa latencja, możliwe nieaktualne odczyty) to właśnie wybór z części „ELC”.

Przykłady klasyfikacji z artykułu Abadiego (opisują domyślne konfiguracje z czasu publikacji, czyli 2012 roku;
wiele z tych systemów pozwala zmienić zachowanie ustawieniami):
- **PA/EL**: Dynamo, Cassandra, Riak. Wybierają dostępność podczas podziału i niską latencję na co dzień.
- **PC/EC**: systemy w pełni ACID, np. VoltDB/H-Store, Megastore. Trzymają spójność i płacą za nią dostępnością
  i latencją.

Brewer łączy oba światy jednym spostrzeżeniem: w praktyce istota CAP rozgrywa się podczas **przekroczenia
limitu czasu** (timeout). Węzeł, który nie doczekał się odpowiedzi, musi zdecydować: przerwać operację
(mniejsza dostępność) czy kontynuować (ryzyko niespójności). Długie opóźnienie i podział sieci są z punktu
widzenia węzła nie do odróżnienia.

:::cloze{id=pacelc-cloze}
text: "PACELC: podczas podziału sieci system wybiera między dostępnością a spójnością, a w normalnej pracy między {{c1::latencją}} a {{c2::spójnością}}."
accept: {c1: ["latencja", "latency", "opóźnieniem", "czasem odpowiedzi"], c2: ["spójność", "consistency", "spojnoscia"]}
explanation: "Druga część jest ważna na co dzień: każda gwarancja aktualnych odczytów wymaga koordynacji między kopiami, a koordynacja zajmuje czas."
:::

## Kworum: N, R, W
Systemy w stylu Dynamo pozwalają ustawić kompromis liczbami (definicje z artykułu o Dynamo):

- **N**: na ilu węzłach trzymana jest każda wartość,
- **W**: ile węzłów musi potwierdzić zapis, żeby uznać go za udany,
- **R**: ile węzłów musi odpowiedzieć przy odczycie.

Jeśli **R + W > N**, to zbiór węzłów odczytu i zbiór węzłów zapisu mają co najmniej jeden wspólny węzeł,
więc odczyt trafi na co najmniej jedną kopię z najnowszym potwierdzonym zapisem. Typowa konfiguracja
podana w artykule to (N, R, W) = (3, 2, 2).

Kompromisy:
- Małe R i W (np. 1 i 1) dają niską latencję i wysoką dostępność, ale odczyt może trafić na starą kopię.
- Duże R i W dają aktualniejsze odczyty, ale latencję wyznacza najwolniejszy z wymaganych węzłów,
  a przy awarii kilku węzłów operacje przestają się udawać.

Zastrzeżenie dla dociekliwych: sam warunek R + W > N nie daje jeszcze linearyzowalności. Równoległe zapisy,
częściowo nieudane zapisy i luźne kworum (sloppy quorum) używane w Dynamo mogą nadal prowadzić do
nieaktualnych odczytów. Na rozmowie mów „nakładające się kworum zwiększa szansę na aktualny odczyt”,
a nie „gwarantuje silną spójność”.

:::quiz_single{id=kworum}
question: "Klaster trzyma każdą wartość na N = 3 węzłach. Która konfiguracja zapewnia, że zbiory węzłów odczytu i zapisu zawsze mają wspólny węzeł?"
options:
  - {text: "W = 2, R = 2", correct: true}
  - {text: "W = 1, R = 1", correct: false, why: "1 + 1 = 2 nie jest większe od 3. Zapis może trafić na jeden węzeł, a odczyt na inny."}
  - {text: "W = 2, R = 1", correct: false, why: "2 + 1 = 3 nie jest większe od 3. Odczyt może trafić akurat na ten jeden węzeł, który nie dostał zapisu."}
explanation: "Warunek to R + W > N. Dla N = 3 spełniają go np. (2, 2), (3, 1) i (1, 3)."
:::

## Sprawdź się

:::match{id=cap-def}
question: "Dopasuj literę z CAP do ścisłej definicji."
explanation: "Twierdzenie jest prawdziwe tylko przy tych wąskich definicjach. Potoczne znaczenia tych słów są szersze."
pairs:
  - {left: "C", right: "linearyzowalność: system zachowuje się jak jedna kopia danych"}
  - {left: "A", right: "każdy działający węzeł odpowiada bez błędu na każde zapytanie"}
  - {left: "P", right: "system działa mimo gubienia i opóźniania wiadomości w sieci"}
:::

:::quiz_multi{id=cap-mity}
question: "Które zdania są zgodne z tym, co piszą Brewer i Kleppmann?"
options:
  - {text: "Gdy sieć działa poprawnie, system może być jednocześnie spójny i dostępny", correct: true}
  - {text: "Wybór między spójnością a dostępnością może być różny dla różnych operacji w tym samym systemie", correct: true}
  - {text: "Baza z jednym liderem i asynchronicznymi replikami do odczytu nie spełnia ścisłej definicji ani C, ani A", correct: true}
  - {text: "Projektant może zrezygnować z odporności na podział sieci, żeby mieć C i A", correct: false, why: "Podziały sieci zdarzają się niezależnie od projektu. Można tylko zdecydować, jak system się wtedy zachowa."}
:::

:::true_false{id=nosql-transakcje}
statement: "Bazy NoSQL z definicji nie obsługują transakcji, a bazy SQL z definicji się nie skalują."
answer: false
why: "Wiele baz NoSQL ma dziś transakcje, a bazy relacyjne skaluje się replikami i shardingiem. Różnica leży w modelu danych i w tym, jakie zapytania są tanie, a nie w prostych etykietach."
:::

:::quiz_single{id=pacelc-przyklad}
question: "Baza działa bez żadnych awarii. Włączasz replikację synchroniczną do drugiego regionu i czas zapisu rośnie z 5 ms do 80 ms. Która część PACELC to opisuje?"
options:
  - {text: "„ELC”: w normalnej pracy płacisz latencją za spójność", correct: true}
  - {text: "„PAC”: wybór między dostępnością a spójnością", correct: false, why: "Ta część dotyczy zachowania podczas podziału sieci, a tu sieć działa."}
  - {text: "Żadna, PACELC dotyczy tylko awarii", correct: false, why: "Właśnie część „E” (else) rozszerza CAP o sytuację bez awarii."}
explanation: "Zapis czeka na potwierdzenie z odległego regionu, a pakiet między regionami to dziesiątki milisekund. To cena za to, że potwierdzony zapis istnieje w obu regionach."
:::

:::flashcard{id=cap-na-rozmowie}
front: "Jak mówić o CAP na rozmowie zamiast „to baza CP/AP”?"
back: "Opisz, co system robi podczas podziału sieci dla konkretnej operacji: odrzuca zapytania po stronie mniejszości (zachowuje spójność, traci dostępność) czy odpowiada lokalnie (zachowuje dostępność, ryzykuje nieaktualne dane). Dodaj, że w normalnej pracy kompromis dotyczy latencji i spójności (PACELC)."
:::

:::flashcard{id=trzy-spojnosci}
front: "Trzy różne znaczenia słowa „spójność”"
back: "1) ACID: transakcja nie łamie reguł integralności danych. 2) CAP: linearyzowalność, czyli system zachowuje się jak jedna kopia. 3) Spójność ostateczna (eventual consistency): kopie kiedyś się zrównają, jeśli ustaną zapisy."
:::
