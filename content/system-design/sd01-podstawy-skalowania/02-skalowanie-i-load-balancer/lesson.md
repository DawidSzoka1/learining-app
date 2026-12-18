---
id: sd01-podstawy-skalowania.l02
title: "Skalowanie pionowe i poziome, load balancer, bezstanowość"
estimated_minutes: 40
objectives:
  - "Porównuję skalowanie pionowe i poziome i wiem, kiedy które wybrać"
  - "Wiem, co robi load balancer, jakie ma algorytmy i po co mu health checki"
  - "Rozumiem, dlaczego serwery aplikacji powinny być bezstanowe i gdzie wtedy trzymać stan"
  - "Liczę dostępność układu szeregowego i równoległego"
sources:
  - title: "System Design Primer: load balancer, availability patterns"
    url: "https://github.com/donnemartin/system-design-primer"
    kind: article
  - title: "nginx: Using nginx as HTTP load balancer"
    url: "https://nginx.org/en/docs/http/load_balancing.html"
    kind: docs
  - title: "Google SRE Book, rozdz. 20: Load Balancing in the Datacenter"
    url: "https://sre.google/sre-book/load-balancing-datacenter/"
    kind: book
---
## Skalowanie pionowe
**Skalowanie pionowe** (vertical scaling, scale up) to wymiana maszyny na mocniejszą: więcej rdzeni, więcej
pamięci RAM, szybsze dyski.

Zalety:
- Nie zmieniasz architektury ani kodu. To często najtańsza pierwsza decyzja.
- Nie pojawiają się problemy systemów rozproszonych: wszystko nadal dzieje się na jednej maszynie.

Wady:
- **Ma sufit.** Największa dostępna maszyna kiedyś przestanie wystarczać.
- **Jedna maszyna to pojedynczy punkt awarii** (SPOF, single point of failure). Gdy padnie, pada cały serwis.
- Wymiana maszyny zwykle oznacza przerwę w działaniu.

Na rozmowie nie odrzucaj skalowania pionowego z góry. Zdanie „zacznę od jednej mocnej bazy, bo dane mieszczą się
na jednej maszynie” świadczy o rozsądku, o ile dodasz, co zrobisz, gdy przestaną się mieścić.

## Skalowanie poziome
**Skalowanie poziome** (horizontal scaling, scale out) to dokładanie kolejnych maszyn, które robią tę samą pracę.

Zalety:
- Nie ma twardego sufitu: dokładasz maszyny w miarę wzrostu ruchu.
- Awaria jednej maszyny zabiera tylko część pojemności, a nie cały serwis.
- Można dokładać i zdejmować maszyny automatycznie, zależnie od ruchu (autoscaling).

Koszty:
- Ktoś musi rozdzielać ruch między maszyny. To zadanie load balancera.
- Maszyny nie mogą trzymać u siebie danych, których potrzebuje następne zapytanie. To wymóg bezstanowości.
- Pojawiają się problemy systemów rozproszonych: sieć między maszynami zawodzi, dane trzeba replikować,
  wdrożenia obejmują wiele maszyn.

Serwery aplikacji skaluje się poziomo łatwo. Bazy danych dużo trudniej, bo trzymają stan. Dlatego typowa
kolejność to: skaluj poziomo aplikację, a bazę najpierw pionowo, potem replikami do odczytu, a na końcu
shardingiem (o tym w module o bazach danych).

:::quiz_single{id=pion-czy-poziom}
question: "Serwis działa na jednym serwerze aplikacji i jednej bazie. Procesor serwera aplikacji jest stale zajęty w 95%, a baza w 10%. Awaria serwera aplikacji tydzień temu wyłączyła cały serwis. Co proponujesz w pierwszej kolejności?"
options:
  - {text: "Kilka serwerów aplikacji za load balancerem", correct: true}
  - {text: "Sharding bazy danych", correct: false, why: "Baza jest obciążona w 10%. Dzielenie jej na części nie rozwiąże problemu procesora w aplikacji i bardzo skomplikuje system."}
  - {text: "Jeden dwa razy mocniejszy serwer aplikacji", correct: false, why: "Pomoże na procesor, ale nadal jedna awaria wyłącza cały serwis."}
explanation: "Skalowanie poziome aplikacji rozwiązuje jednocześnie dwa problemy: brak mocy i pojedynczy punkt awarii."
:::

## Load balancer
**Load balancer** (LB) stoi przed grupą serwerów i rozdziela między nie zapytania. Klient zna tylko adres load
balancera.

Co daje:
- Rozkłada ruch, więc żaden serwer nie jest przeciążony, gdy inne się nudzą.
- Nie wysyła ruchu do serwerów, które nie działają.
- Pozwala wymieniać serwery bez przerwy: wyłączasz jeden, wdrażasz, włączasz, przechodzisz do następnego.
- Często kończy połączenie TLS, więc serwery aplikacji nie zajmują się szyfrowaniem.

Dwa poziomy działania:
- **L4** (warstwa transportowa): decyzja zapada na podstawie adresów IP i portów, bez zaglądania w treść.
- **L7** (warstwa aplikacji): load balancer rozumie HTTP, więc może kierować ruch według ścieżki, nagłówka
  albo ciasteczka, np. `/api/` do jednej grupy serwerów, a `/static/` do innej.

Sam load balancer też może paść, więc w produkcji działa co najmniej w parze (aktywny i zapasowy albo kilka
aktywnych). W chmurze dostajesz to jako usługę zarządzaną.

## Algorytmy rozdzielania ruchu
Dokumentacja nginx opisuje trzy podstawowe metody:

- **Round robin**: kolejne zapytania trafiają do kolejnych serwerów po kolei. To metoda domyślna w nginx.
  Można nadać serwerom wagi, np. mocniejszy serwer dostaje 3 zapytania na każde 5.
- **Least connections** (w nginx `least_conn`): następne zapytanie trafia do serwera z najmniejszą liczbą
  aktywnych połączeń. Lepsze, gdy zapytania mają bardzo różny czas trwania.
- **IP hash**: serwer wybiera funkcja skrótu z adresu IP klienta, więc ten sam klient trafia zawsze na ten sam
  serwer (dopóki ten serwer działa).

Książka Google o SRE zwraca uwagę na pułapkę metody „najmniej połączeń”: serwer, który jest zepsuty i szybko
odpowiada błędami, ma mało aktywnych połączeń, więc zaczyna dostawać coraz więcej ruchu. Dlatego load balancer
powinien brać pod uwagę także błędy.

:::quiz_single{id=least-conn}
question: "Część zapytań do API trwa 10 ms, a część (generowanie raportu) 5 sekund. Przy round robin niektóre serwery mają naraz kilka raportów, a inne stoją puste. Która metoda pomoże?"
options:
  - {text: "Least connections: nowe zapytanie trafia do serwera z najmniejszą liczbą aktywnych połączeń", correct: true}
  - {text: "IP hash: ten sam klient zawsze na ten sam serwer", correct: false, why: "IP hash nie patrzy na obciążenie. Klient, który generuje wiele raportów, zajmie jeden serwer w całości."}
  - {text: "Round robin z równymi wagami", correct: false, why: "To jest obecna konfiguracja. Round robin liczy zapytania, a nie to, ile z nich wciąż trwa."}
explanation: "Round robin zakłada, że zapytania kosztują podobnie. Gdy tak nie jest, lepiej kierować się liczbą zapytań w toku."
:::

:::true_false{id=szybkie-bledy}
statement: "Przy metodzie „najmniej połączeń” zepsuty serwer, który natychmiast odpowiada błędem 500, może dostawać więcej ruchu niż zdrowe serwery."
answer: true
why: "Szybkie błędy oznaczają mało aktywnych połączeń, więc serwer wygląda na najmniej obciążony. Dlatego potrzebne są health checki i liczenie błędów."
:::

## Health checki
Load balancer musi wiedzieć, które serwery żyją. Robi to na dwa sposoby:

- **Pasywnie**: obserwuje prawdziwe zapytania. W nginx parametr `max_fails` określa, ile kolejnych nieudanych
  prób w czasie `fail_timeout` oznacza serwer jako niedziałający (domyślnie `max_fails` to 1).
- **Aktywnie**: sam co kilka sekund odpytuje specjalny adres, np. `/healthz`, i wyłącza serwer z puli, gdy
  ten nie odpowiada poprawnie.

Dobre praktyki:
- Endpoint health checka powinien być tani i sprawdzać to, czy **ten serwer** potrafi obsłużyć zapytanie.
  Jeśli health check sprawdza także wspólną bazę i baza na chwilę zwolni, wszystkie serwery naraz zostaną
  uznane za zepsute i load balancer nie będzie miał dokąd wysłać ruchu.
- Przy wyłączaniu serwer powinien najpierw przestać przyjmować nowe zapytania i dokończyć te, które trwają.
  Książka Google o SRE nazywa ten stan „lame duck”: serwer jeszcze obsługuje, ale prosi klientów, żeby nie
  wysyłali nowych zapytań.

:::quiz_single{id=healthcheck-baza}
question: "Health check każdego z 20 serwerów aplikacji wykonuje zapytanie do wspólnej bazy danych. Baza ma 30 sekund przeciążenia. Co się stanie?"
options:
  - {text: "Wszystkie serwery naraz zostaną uznane za niedziałające i serwis przestanie odpowiadać, także na zapytania, które bazy nie potrzebują", correct: true}
  - {text: "Load balancer przekieruje ruch do zdrowych serwerów", correct: false, why: "Żaden serwer nie przejdzie health checka, bo wszystkie zależą od tej samej bazy."}
  - {text: "Nic, health check nie wpływa na ruch", correct: false, why: "Wynik health checka decyduje, czy serwer jest w puli load balancera."}
explanation: "Health check ma odpowiadać na pytanie „czy ten konkretny serwer jest sprawny”. Awaria wspólnej zależności to inny problem i wyłączenie wszystkich serwerów go nie rozwiąże."
:::

## Bezstanowość
Serwer jest **bezstanowy** (stateless), gdy do obsłużenia zapytania nie potrzebuje niczego, co zapamiętał
z poprzednich zapytań tego samego użytkownika. Wszystko, co trzeba pamiętać, leży we wspólnym magazynie.

Przykład problemu: sesja logowania trzymana w pamięci procesu. Użytkownik loguje się na serwerze A, następne
zapytanie load balancer wysyła na serwer B, a B nic nie wie o sesji. Użytkownik jest wylogowany.

Dwa rozwiązania:
1. **Sticky sessions** (lepkie sesje): load balancer zawsze kieruje danego użytkownika na ten sam serwer, np.
   przez IP hash albo ciasteczko. Działa, ale gdy serwer padnie albo zostanie wyłączony przy wdrożeniu, sesje
   znikają. Ruch rozkłada się też mniej równo.
2. **Stan na zewnątrz**: sesje w Redisie albo w bazie, pliki w magazynie obiektów, a nie na dysku serwera.
   Wtedy dowolny serwer obsłuży dowolne zapytanie. To rozwiązanie docelowe.

W Django sesje domyślnie leżą w bazie danych, więc aplikacja jest pod tym względem bezstanowa od początku.
Problemem bywają pliki wgrywane przez użytkowników na lokalny dysk i cache w pamięci procesu.

Zysk z bezstanowości: serwery są wymienne. Można je dodawać, usuwać i restartować w dowolnej chwili, a to jest
warunek autoscalingu i wdrożeń bez przerwy.

:::quiz_multi{id=stan}
question: "Które z tych rzeczy łamią bezstanowość serwera aplikacji?"
options:
  - {text: "Sesje użytkowników w słowniku w pamięci procesu", correct: true}
  - {text: "Zdjęcia profilowe zapisywane na lokalnym dysku serwera", correct: true}
  - {text: "Sesje użytkowników w Redisie wspólnym dla wszystkich serwerów", correct: false, why: "Stan leży poza serwerem aplikacji, więc dowolny serwer obsłuży dowolne zapytanie."}
  - {text: "Stała konfiguracja wczytana przy starcie z pliku, identyczna na każdym serwerze", correct: false, why: "Dane identyczne na każdym serwerze i niezmienne między zapytaniami nie są stanem użytkownika."}
explanation: "Test jest prosty: czy po restarcie serwera albo przeniesieniu użytkownika na inny serwer coś zginie?"
:::

## Dostępność w liczbach
**Dostępność** (availability) to ułamek czasu, w którym serwis działa. Podaje się ją w „dziewiątkach”:

| Dostępność | Dopuszczalna niedostępność w roku |
|---|---|
| 99% | około 3,65 dnia |
| 99,9% | około 8,8 godziny |
| 99,99% | około 53 minuty |

Jak dostępność składa się z części (przy założeniu, że awarie są niezależne):
- **Szeregowo** (zapytanie wymaga obu części): mnożysz dostępności. Dwie części po 99,9% dają razem około 99,8%.
  Każda dodatkowa zależność na ścieżce zapytania obniża dostępność całości.
- **Równolegle** (wystarczy, że działa jedna z kopii): mnożysz niedostępności. Dwie kopie po 99% dają
  1 − 0,01 × 0,01 = 99,99%.

Stąd bierze się redundancja: kilka kopii każdego elementu i brak pojedynczych punktów awarii. Założenie
o niezależności jest ważne: dwie kopie w tej samej serwerowni padną razem przy awarii zasilania.

:::code_output{id=dostepnosc}
question: "Zapytanie przechodzi przez load balancer (99,99%), serwer aplikacji (99,9%) i bazę (99,9%). Co wypisze kod?"
code: |
  a = 0.9999 * 0.999 * 0.999
  print(round(a * 100, 2))
answer: "99.79"
distractors: ["99.99", "99.9", "99.999"]
why: "W układzie szeregowym dostępności się mnoży, więc całość jest mniej dostępna niż najsłabszy element."
:::

## Sprawdź się

:::match{id=pojecia}
question: "Dopasuj pojęcie do opisu."
pairs:
  - {left: "Skalowanie pionowe", right: "mocniejsza maszyna zamiast obecnej"}
  - {left: "Skalowanie poziome", right: "więcej maszyn wykonujących tę samą pracę"}
  - {left: "SPOF", right: "element, którego awaria wyłącza cały system"}
  - {left: "Sticky sessions", right: "ten sam użytkownik trafia zawsze na ten sam serwer"}
explanation: "Skalowanie pionowe ma sufit i zostawia SPOF. Skalowanie poziome wymaga load balancera i bezstanowych serwerów. Sticky sessions to obejście braku bezstanowości: działa, dopóki serwer użytkownika żyje."
:::

:::quiz_single{id=l4-l7}
question: "Chcesz kierować zapytania o ścieżce `/api/` do serwerów API, a `/static/` do serwerów plików. Jakiego load balancera potrzebujesz?"
options:
  - {text: "L7, bo musi rozumieć protokół HTTP i ścieżkę zapytania", correct: true}
  - {text: "L4, bo jest szybszy", correct: false, why: "L4 widzi tylko adresy IP i porty. Ścieżka jest w treści zapytania HTTP, do której L4 nie zagląda."}
  - {text: "Dowolnego, to zależy tylko od algorytmu round robin", correct: false, why: "Algorytm wybiera serwer w grupie. Wybór grupy według ścieżki wymaga czytania HTTP."}
:::

:::true_false{id=sufit}
statement: "Skalowanie pionowe bazy danych jest zawsze błędem i na rozmowie należy od razu proponować sharding."
answer: false
why: "Mocniejsza maszyna jest najprostszym rozwiązaniem, dopóki dane i ruch się na niej mieszczą. Sharding dodaje dużo złożoności i sięga się po niego, gdy prostsze metody przestają wystarczać."
:::

:::quiz_single{id=rownolegle}
question: "Masz dwa niezależne serwery, każdy o dostępności 99%. Serwis działa, gdy działa przynajmniej jeden. Jaka jest dostępność serwisu?"
options:
  - {text: "99,99%", correct: true}
  - {text: "98,01%", correct: false, why: "To wynik dla układu szeregowego (0,99 × 0,99), w którym muszą działać oba serwery."}
  - {text: "99%", correct: false, why: "Druga kopia pomaga: serwis pada tylko wtedy, gdy obie kopie padną jednocześnie."}
explanation: "Niedostępność to 0,01 × 0,01 = 0,0001, więc dostępność to 99,99%. Warunkiem jest niezależność awarii."
:::

:::order{id=kolejnosc-skalowania}
question: "Ułóż typową kolejność działań, gdy ruch w serwisie rośnie (od pierwszego do ostatniego)."
steps:
  - "Mocniejsza maszyna i optymalizacja zapytań"
  - "Kilka bezstanowych serwerów aplikacji za load balancerem"
  - "Cache i repliki bazy do odczytu"
  - "Sharding bazy danych"
explanation: "Zaczyna się od kroków najtańszych i najmniej skomplikowanych. Sharding jest na końcu, bo zmienia model danych, utrudnia zapytania między shardami i transakcje. To typowa kolejność, a nie sztywna reguła: liczby z szacowania mogą ją zmienić."
:::

:::flashcard{id=lame-duck}
front: "Jak poprawnie wyłączyć serwer za load balancerem?"
back: "Najpierw serwer przestaje przyjmować nowe zapytania (health check zaczyna zwracać błąd albo serwer zgłasza stan „lame duck”), potem kończy zapytania, które trwają, i dopiero wtedy się wyłącza. Dzięki temu użytkownicy nie widzą zerwanych połączeń."
:::
