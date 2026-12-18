---
id: sd04-kolejki-async.l01
title: "Kolejki, gwarancje dostarczenia i idempotencja"
estimated_minutes: 50
objectives:
  - "Wiem, kiedy przenieść pracę poza obsługę zapytania i co to kosztuje"
  - "Odróżniam kolejkę wiadomości od logu i dobieram narzędzie do potrzeb"
  - "Wyjaśniam at-most-once, at-least-once i exactly-once oraz to, skąd biorą się duplikaty"
  - "Projektuję idempotentnego konsumenta, ponowienia z backoffem, dead letter queue i backpressure"
sources:
  - title: "Apache Kafka: Design"
    url: "https://kafka.apache.org/44/design/design/"
    kind: docs
  - title: "Amazon SQS: Visibility timeout"
    url: "https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html"
    kind: docs
  - title: "Amazon SQS: Dead-letter queues"
    url: "https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html"
    kind: docs
  - title: "AWS Builders' Library: Timeouts, retries, and backoff with jitter"
    url: "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/"
    kind: article
  - title: "AWS Builders' Library: Making retries safe with idempotent APIs"
    url: "https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/"
    kind: article
  - title: "AWS Builders' Library: Avoiding insurmountable queue backlogs"
    url: "https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/"
    kind: article
---
## Po co przetwarzanie asynchroniczne
W przetwarzaniu **synchronicznym** użytkownik czeka, aż cała praca się skończy. W **asynchronicznym** serwis
przyjmuje zlecenie, zapisuje je w kolejce, od razu odpowiada „przyjęto”, a pracę wykonuje później osobny
proces, zwany **konsumentem** albo workerem. Ten, kto wkłada wiadomości do kolejki, to **producent**.

Przykład: po złożeniu zamówienia trzeba wysłać e-mail, wygenerować fakturę PDF i powiadomić magazyn.
Jeśli robisz to w trakcie obsługi zapytania, użytkownik czeka kilka sekund, a awaria serwera pocztowego
psuje składanie zamówień.

Co daje kolejka:
- **Krótszy czas odpowiedzi**: wolna praca znika ze ścieżki zapytania.
- **Rozdzielenie awarii**: gdy konsument nie działa, wiadomości czekają, a producent pracuje dalej.
- **Wygładzenie szczytów**: nagły wzrost ruchu wydłuża kolejkę, zamiast przeciążać bazę. Konsumenci
  pracują w swoim tempie.
- **Niezależne skalowanie**: dokładasz konsumentów, gdy kolejka rośnie.

Co kosztuje:
- Wynik nie jest dostępny od razu. Trzeba zaprojektować, jak użytkownik się o nim dowie (status zlecenia,
  powiadomienie).
- Dochodzą duplikaty, zmiana kolejności i wiadomości, których nie da się przetworzyć. O tym jest reszta lekcji.
- Kolejka to kolejny element do utrzymania i monitorowania.

W Django tę rolę pełni zwykle Celery z brokerem, np. RabbitMQ albo Redisem.

:::quiz_multi{id=co-do-kolejki}
question: "Które operacje są dobrymi kandydatami do przeniesienia do kolejki?"
options:
  - {text: "Wysłanie e-maila z potwierdzeniem zamówienia", correct: true}
  - {text: "Przeskalowanie wgranego zdjęcia do kilku rozmiarów", correct: true}
  - {text: "Sprawdzenie hasła przy logowaniu", correct: false, why: "Użytkownik potrzebuje wyniku natychmiast, żeby dostać się do aplikacji. To musi być synchroniczne."}
  - {text: "Sprawdzenie, czy miejsce w kinie jest wolne, zanim przyjmiesz płatność", correct: false, why: "Od wyniku zależy dalszy krok użytkownika, więc odpowiedź musi przyjść od razu."}
explanation: "Do kolejki trafia praca, której wyniku użytkownik nie potrzebuje natychmiast, zwłaszcza wolna albo zależna od zawodnych usług zewnętrznych."
:::

## Kolejka wiadomości a log
Pod słowem „kolejka” kryją się dwa różne modele.

**Kolejka wiadomości** (message queue, np. Amazon SQS, RabbitMQ):
- Wiadomość trafia do **jednego** z konsumentów. Wielu konsumentów dzieli się pracą.
- Po potwierdzeniu przetworzenia wiadomość jest **usuwana**.
- Naturalne zastosowanie: zadania do wykonania (wyślij e-mail, przetwórz plik).

**Log** (np. Apache Kafka):
- Wiadomości są **dopisywane na koniec** uporządkowanego logu i **zostają** po przeczytaniu. Kafka nie usuwa
  ich po konsumpcji, tylko po ustalonym czasie albo po przekroczeniu rozmiaru (retencja).
- Konsument sam pamięta, dokąd doczytał. Ta pozycja to **offset**. Może cofnąć offset i przeczytać dane ponownie.
- Wielu niezależnych odbiorców może czytać ten sam log, każdy we własnym tempie.
- Temat (topic) dzieli się na **partycje**. Kolejność jest zagwarantowana **w obrębie jednej partycji**,
  nie w całym temacie. W grupie konsumentów każdą partycję czyta w danej chwili dokładnie jeden konsument.
- Naturalne zastosowanie: strumień zdarzeń, które interesują wiele systemów („zamówienie złożone”
  czytają fakturowanie, magazyn i analityka), oraz możliwość odtworzenia historii.

Jak utrzymać kolejność tam, gdzie jest ważna: wiadomości o tym samym kluczu (np. identyfikatorze zamówienia)
kieruje się do tej samej partycji. Zdarzenia jednego zamówienia są wtedy po kolei, a różne zamówienia
przetwarzają się równolegle.

:::match{id=kolejka-log}
question: "Dopasuj cechę do modelu."
explanation: "Kolejka rozdziela zadania między pracowników. Log przechowuje historię zdarzeń dla wielu niezależnych czytelników."
pairs:
  - {left: "Wiadomość znika po potwierdzeniu przetworzenia", right: "kolejka wiadomości"}
  - {left: "Konsument pamięta offset i może cofnąć się do starszych danych", right: "log"}
  - {left: "Kolejność gwarantowana w obrębie partycji", right: "log podzielony na partycje"}
:::

:::quiz_single{id=log-czy-kolejka}
question: "Zdarzenie „użytkownik się zarejestrował” ma trafić do trzech niezależnych systemów: wysyłki e-maili, analityki i systemu antyfraudowego. Za miesiąc dojdzie czwarty, który chce przetworzyć też zdarzenia historyczne. Co pasuje lepiej?"
options:
  - {text: "Log (np. Kafka): każdy system czyta te same zdarzenia we własnym tempie, a nowy może zacząć od początku zachowanej historii", correct: true}
  - {text: "Jedna klasyczna kolejka, z której czytają wszystkie trzy systemy", correct: false, why: "W kolejce wiadomość trafia do jednego konsumenta, więc każde zdarzenie dostałby tylko jeden z trzech systemów."}
  - {text: "Synchroniczne wywołanie trzech systemów podczas rejestracji", correct: false, why: "Rejestracja byłaby tak wolna i zawodna jak najsłabszy z tych systemów, a czwarty system nie dostałby historii."}
explanation: "Log oddziela zapisanie zdarzenia od tego, kto i kiedy je czyta. Zasięg historii ogranicza ustawiona retencja."
:::

## Gwarancje dostarczenia
Dokumentacja Kafki definiuje trzy semantyki:

- **At-most-once** (co najwyżej raz): wiadomość może zginąć, ale nigdy nie zostanie dostarczona ponownie.
- **At-least-once** (co najmniej raz): wiadomość nie zginie, ale może zostać dostarczona ponownie.
- **Exactly-once** (dokładnie raz): każda wiadomość jest przetworzona raz i tylko raz.

Skąd bierze się różnica: z kolejności dwóch kroków konsumenta.
- Konsument **najpierw zapisuje pozycję (potwierdza), potem przetwarza**. Jeśli padnie między krokami,
  wiadomość nie zostanie przetworzona nigdy. To at-most-once.
- Konsument **najpierw przetwarza, potem potwierdza**. Jeśli padnie między krokami, po restarcie dostanie
  tę samą wiadomość jeszcze raz. To at-least-once.

W SQS działa to przez **visibility timeout**: odebrana wiadomość zostaje w kolejce, ale staje się niewidoczna
dla innych konsumentów (domyślnie na 30 sekund). Jeśli konsument nie usunie jej przed upływem tego czasu,
wiadomość znów staje się widoczna i dostanie ją ten sam lub inny konsument. Dokumentacja SQS zaznacza, że
kolejki standardowe gwarantują dostarczenie co najmniej raz, więc kopia tej samej wiadomości może przyjść
więcej niż raz, a kolejność nie jest ściśle zachowana.

Wniosek praktyczny: **at-least-once to ustawienie domyślne w większości systemów, więc duplikaty są
normalnym zjawiskiem, a nie awarią**. „Exactly-once” w praktyce osiąga się jako at-least-once plus
przetwarzanie, które znosi duplikaty, albo przez transakcje obejmujące i przetwarzanie, i zapis pozycji.

:::quiz_single{id=semantyka}
question: "Konsument pobiera wiadomość, wysyła przelew i dopiero potem potwierdza wiadomość. Proces pada po wysłaniu przelewu, a przed potwierdzeniem. Co się stanie po restarcie?"
options:
  - {text: "Wiadomość zostanie dostarczona ponownie i bez dodatkowych zabezpieczeń przelew wyjdzie drugi raz", correct: true}
  - {text: "Wiadomość przepadnie i przelew nie zostanie nigdy wysłany", correct: false, why: "Przelew już wyszedł, a wiadomość nie została potwierdzona, więc kolejka dostarczy ją jeszcze raz. Utrata grozi przy potwierdzaniu przed przetworzeniem."}
  - {text: "Kolejka wykryje, że przelew już wyszedł, i usunie wiadomość", correct: false, why: "Kolejka nie wie, co konsument zrobił z wiadomością. Zna tylko fakt, że nie dostała potwierdzenia."}
explanation: "Najpierw praca, potem potwierdzenie to at-least-once. Bezpieczne, jeśli przetwarzanie jest idempotentne."
:::

:::true_false{id=visibility}
statement: "W SQS wiadomość odebrana przez konsumenta jest od razu usuwana z kolejki."
answer: false
why: "Wiadomość zostaje w kolejce i jest tylko ukryta na czas visibility timeout. Usuwa ją dopiero konsument po przetworzeniu. Jeśli nie zdąży, wiadomość wraca do obiegu."
:::

## Idempotencja
Operacja jest **idempotentna**, gdy wykonanie jej kilka razy daje ten sam skutek co wykonanie raz.

- Idempotentne z natury: „ustaw status zamówienia na opłacone”, „usuń plik X”, „ustaw saldo na 100”.
- Nieidempotentne z natury: „dodaj 100 do salda”, „wyślij e-mail”, „utwórz zamówienie”.

Jak uczynić operację idempotentną: **klucz idempotencji** (idempotency key). Nadawca nadaje każdej operacji
unikalny identyfikator i wysyła go razem z nią. Przy ponowieniu wysyła **ten sam** identyfikator.
Odbiorca zapisuje identyfikatory przetworzonych operacji i pomija powtórki.

Tak robi Stripe (nagłówek `Idempotency-Key`), żeby ponowione zapytanie o płatność nie obciążyło klienta
dwa razy, i tak robi Amazon EC2 (parametr `ClientToken`).

Dwa szczegóły, o które dopytują na rozmowach:
1. **Zapis klucza i skutek operacji muszą być atomowe**: albo oba, albo żadne. Builders' Library podkreśla
   to wprost. Jeśli zapiszesz skutek, a padniesz przed zapisaniem klucza, powtórka wykona operację drugi raz.
   Najprościej użyć jednej transakcji w bazie: wstaw wiersz z kluczem (z ograniczeniem unikalności)
   i wykonaj zmianę.
2. **Ten sam klucz z innymi parametrami** to błąd nadawcy. Według Builders' Library serwis powinien wtedy
   zwrócić błąd walidacji, a nie traktować zapytania jako powtórki.

Efekty poza bazą (e-mail, wywołanie obcego API) nie mieszczą się w transakcji. Tam przekazuje się klucz
idempotencji dalej, jeśli obce API go obsługuje, albo akceptuje rzadki duplikat.

:::code_output{id=idempotentny-konsument}
question: "Konsument dostaje tę samą wiadomość dwa razy. Co wypisze kod?"
code: |
  saldo = 0
  przetworzone = set()

  def obsluz(wiadomosc):
      global saldo
      if wiadomosc["id"] in przetworzone:
          return
      saldo += wiadomosc["kwota"]
      przetworzone.add(wiadomosc["id"])

  for w in [{"id": "a1", "kwota": 50},
            {"id": "a1", "kwota": 50},
            {"id": "b2", "kwota": 20}]:
      obsluz(w)
  print(saldo)
answer: "70"
distractors: ["120", "50", "100"]
why: "Druga wiadomość o identyfikatorze `a1` jest pomijana, bo ten identyfikator jest już w zbiorze przetworzonych. W prawdziwym systemie zbiór i saldo zapisuje się w jednej transakcji bazy danych."
:::

:::quiz_single{id=idempotentne}
question: "Która operacja jest idempotentna bez żadnych dodatkowych zabezpieczeń?"
options:
  - {text: "`UPDATE zamowienia SET status = 'oplacone' WHERE id = 7`", correct: true}
  - {text: "`UPDATE konta SET saldo = saldo - 100 WHERE id = 7`", correct: false, why: "Każde wykonanie odejmuje kolejne 100. Dwa wykonania dają inny wynik niż jedno."}
  - {text: "`INSERT INTO platnosci (kwota) VALUES (100)`", correct: false, why: "Każde wykonanie tworzy nowy wiersz, chyba że tabela ma unikalny klucz idempotencji."}
explanation: "Ustawienie wartości jest idempotentne, zmiana względem obecnej wartości nie jest. Często da się przeprojektować operację z drugiej postaci na pierwszą."
:::

## Ponowienia, backoff i jitter
Gdy przetwarzanie się nie uda (błąd sieci, chwilowo niedostępna usługa), próbuje się ponownie. Ponowienia
są jednak, jak ujmuje to Builders' Library, samolubne: klient zabiera więcej czasu serwera, żeby zwiększyć
własną szansę na sukces. Przy przeciążeniu ponowienia dokładają ruchu i utrudniają powrót do zdrowia.

Zasady:
- **Exponential backoff**: po każdej nieudanej próbie czekaj dłużej, np. 1 s, 2 s, 4 s, 8 s. Ustal górny
  limit czasu i limit liczby prób.
- **Jitter**: dodaj do czasu oczekiwania składnik losowy. Bez niego wszyscy klienci, którym nie udało się
  w tej samej chwili, ponowią w tej samej chwili i znowu przeciążą serwis.
- **Ponawiaj w jednym miejscu.** Jeśli każda warstwa systemu ponawia po swojemu, próby się mnożą. Przykład
  z Builders' Library: pięć warstw wywołań, każda z trzema próbami, może zwiększyć obciążenie bazy
  na samym dole 243 razy (3 do potęgi 5).
- **Ponawiaj tylko operacje idempotentne** i tylko błędy przejściowe. Błąd „niepoprawne dane” nie zniknie
  po dziesiątej próbie.

## Dead letter queue
Niektórych wiadomości nie da się przetworzyć nigdy: mają zły format, odwołują się do usuniętego rekordu albo
trafiają na błąd w kodzie konsumenta. Taka **zatruta wiadomość** (poison message) wraca do kolejki po każdej
nieudanej próbie i w najgorszym razie blokuje przetwarzanie pozostałych.

Rozwiązanie: **dead letter queue** (DLQ), osobna kolejka na wiadomości, których nie udało się przetworzyć
po określonej liczbie prób. W SQS ustawia się to parametrem `maxReceiveCount`: jest to liczba odebrań
wiadomości z kolejki źródłowej, po której zostaje ona przeniesiona do DLQ.

Co zyskujesz:
- Główna kolejka działa dalej.
- Problematyczne wiadomości nie giną: można je obejrzeć, znaleźć przyczynę, naprawić kod i wysłać je
  ponownie do kolejki źródłowej (redrive).

Dobre praktyki:
- **Alarm na niepustą DLQ.** DLQ, której nikt nie ogląda, to ciche gubienie danych.
- `maxReceiveCount` nie za niski: dokumentacja SQS ostrzega, że przy wartości 1 pojedyncze niepowodzenie
  od razu przenosi wiadomość do DLQ.
- Ostrożnie przy ścisłej kolejności: przeniesienie wiadomości do DLQ zmienia kolejność przetwarzania.

:::quiz_single{id=dlq}
question: "Jedna wiadomość o błędnym formacie powoduje wyjątek w konsumencie. Wraca do kolejki, jest pobierana znowu i tak w kółko, zajmując konsumentów. Co jest właściwym rozwiązaniem?"
options:
  - {text: "Limit prób i przeniesienie wiadomości do dead letter queue z alarmem", correct: true}
  - {text: "Potwierdzanie każdej wiadomości przed przetworzeniem", correct: false, why: "Zatruta wiadomość zniknie, ale razem z nią każda inna, której przetwarzanie przerwie awaria. Zamieniasz at-least-once na at-most-once."}
  - {text: "Dodanie większej liczby konsumentów", correct: false, why: "Więcej konsumentów będzie w kółko przetwarzać tę samą zatrutą wiadomość."}
  - {text: "Łapanie wszystkich wyjątków i ciche pomijanie wiadomości", correct: false, why: "Kolejka się odblokuje, ale wiadomości znikną bez śladu i nikt nie dowie się o błędzie."}
:::

## Backpressure i rosnąca kolejka
Kolejka wygładza szczyty tylko wtedy, gdy **średnio** konsumenci przetwarzają szybciej, niż producenci
wysyłają. Jeśli jest odwrotnie, kolejka rośnie bez końca.

Builders' Library opisuje to jako dwa tryby pracy systemu z kolejką: szybki, gdy kolejka jest krótka,
i wolny, gdy powstaje zaległość (backlog), a opóźnienie stale rośnie. Wyjście z zaległości wymaga
zapasu mocy ponad zwykły ruch i może trwać godzinami. Co gorsza, system mozolnie przetwarza stare
wiadomości, które często nikomu nie są już potrzebne, a nowe czekają na końcu.

**Backpressure** (ciśnienie zwrotne) to mechanizm, którym przeciążony odbiorca hamuje nadawcę:
- **Ograniczona kolejka**: gdy jest pełna, producent dostaje odmowę (np. HTTP 429 albo 503) albo musi
  poczekać. Lepiej szybko odmówić części ruchu, niż przyjąć wszystko i nie obsłużyć nikogo na czas.
- **Model pull**: konsument sam pobiera tyle, ile jest w stanie przetworzyć. Tak działa Kafka; dokumentacja
  podkreśla, że konsument, który nie nadąża, po prostu zostaje w tyle i nadrabia, gdy może.
- **Odrzucanie starych wiadomości** (TTL wiadomości) albo przetwarzanie najpierw najnowszych, gdy stare
  i tak straciły wartość.
- **Skalowanie konsumentów** według długości kolejki.

Co monitorować: nie tylko długość kolejki, ale przede wszystkim **wiek najstarszej wiadomości**. Tysiąc
wiadomości przetwarzanych w sekundę to zdrowa kolejka. Dziesięć wiadomości czekających od godziny to awaria.

:::quiz_single{id=backlog}
question: "Producenci wysyłają 1000 wiadomości na sekundę, a konsumenci przetwarzają 800. Co się stanie, jeśli nic nie zmienisz?"
options:
  - {text: "Kolejka będzie rosła o 200 wiadomości na sekundę, a opóźnienie przetwarzania będzie stale rosło", correct: true}
  - {text: "Kolejka się ustabilizuje, bo wygładza szczyty", correct: false, why: "Kolejka wygładza chwilowe szczyty. Stałej przewagi producentów nad konsumentami nie wyrówna żadna kolejka."}
  - {text: "Kolejka automatycznie spowolni producentów", correct: false, why: "Tylko jeśli zaprojektujesz backpressure, np. ograniczony rozmiar kolejki i odmowę dla producenta."}
explanation: "Rozwiązania: więcej konsumentów, szybsze przetwarzanie, backpressure wobec producentów albo odrzucanie części pracy."
:::

## Sprawdź się

:::match{id=semantyki}
question: "Dopasuj semantykę do opisu."
explanation: "Różnica bierze się z kolejności: potwierdzenie przed przetworzeniem albo po nim."
pairs:
  - {left: "At-most-once", right: "wiadomość może zginąć, ale nie będzie duplikatów"}
  - {left: "At-least-once", right: "wiadomość nie zginie, ale mogą być duplikaty"}
  - {left: "Exactly-once", right: "skutek każdej wiadomości występuje dokładnie raz"}
:::

:::quiz_single{id=atomowosc}
question: "Konsument najpierw zwiększa saldo w bazie, a potem w osobnej operacji zapisuje klucz idempotencji. Jaka jest wada?"
options:
  - {text: "Awaria między tymi krokami sprawi, że powtórzona wiadomość zwiększy saldo drugi raz", correct: true}
  - {text: "Klucz idempotencji zajmuje zbyt dużo miejsca", correct: false, why: "Rozmiar klucza nie ma znaczenia dla poprawności. Problemem jest brak atomowości."}
  - {text: "Żadna, kolejność zapisu nie ma znaczenia", correct: false, why: "Ma: skutek bez zapisanego klucza wygląda dla konsumenta jak operacja niewykonana."}
explanation: "Zapis klucza i skutek muszą być w jednej transakcji: albo oba, albo żadne."
:::

:::quiz_single{id=kolejnosc-partycje}
question: "Temat w Kafce ma 8 partycji. Zdarzenia jednego zamówienia („utworzone”, „opłacone”, „wysłane”) muszą być przetwarzane po kolei. Jak to zapewnić?"
options:
  - {text: "Użyć identyfikatora zamówienia jako klucza wiadomości, żeby wszystkie zdarzenia zamówienia trafiały do tej samej partycji", correct: true}
  - {text: "Nic nie trzeba robić, Kafka gwarantuje kolejność w całym temacie", correct: false, why: "Kolejność jest gwarantowana tylko w obrębie jednej partycji."}
  - {text: "Zwiększyć liczbę konsumentów w grupie", correct: false, why: "Liczba konsumentów nie wpływa na to, do której partycji trafia wiadomość."}
:::

:::order{id=dlq-przeplyw}
question: "Ułóż losy zatrutej wiadomości w systemie z dead letter queue."
explanation: "Dzięki DLQ główna kolejka pracuje dalej, a wiadomość nie ginie i czeka na analizę."
steps:
  - "Konsument pobiera wiadomość i przetwarzanie kończy się błędem"
  - "Wiadomość wraca do kolejki i jest pobierana ponownie, aż wyczerpie limit prób"
  - "Kolejka przenosi wiadomość do dead letter queue"
  - "Alarm informuje zespół, który znajduje przyczynę i poprawia kod"
  - "Wiadomość zostaje ponownie wysłana do kolejki źródłowej"
:::

:::flashcard{id=wiek-wiadomosci}
front: "Jaka metryka najlepiej pokazuje zdrowie kolejki?"
back: "Wiek najstarszej wiadomości (jak długo czeka najstarsza nieprzetworzona wiadomość). Sama długość kolejki myli: długa kolejka przetwarzana szybko jest zdrowa, a krótka, w której wiadomości czekają godzinę, oznacza awarię."
:::
