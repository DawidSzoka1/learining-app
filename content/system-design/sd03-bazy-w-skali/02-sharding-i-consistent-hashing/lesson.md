---
id: sd03-bazy-w-skali.l02
title: "Sharding i consistent hashing"
estimated_minutes: 45
objectives:
  - "Wiem, kiedy sharding jest potrzebny i jakie koszty wprowadza"
  - "Porównuję podział według zakresu i według skrótu klucza oraz dobieram klucz shardowania do zapytań"
  - "Wyjaśniam, dlaczego `hash(klucz) % N` źle znosi zmianę liczby serwerów"
  - "Opisuję consistent hashing z wirtualnymi węzłami i umiem go zaimplementować"
sources:
  - title: "MongoDB Manual: Sharding"
    url: "https://www.mongodb.com/docs/manual/sharding/"
    kind: docs
  - title: "Dynamo: Amazon's Highly Available Key-value Store, sekcja 4.2"
    url: "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"
    kind: article
  - title: "System Design Primer: sharding, federation"
    url: "https://github.com/donnemartin/system-design-primer"
    kind: article
---
## Kiedy sharding
**Sharding** (partycjonowanie poziome) to podział danych jednej tabeli lub kolekcji między wiele serwerów.
Każdy serwer, zwany **shardem**, trzyma inny fragment danych. Dokumentacja MongoDB definiuje sharding jako
metodę rozkładania danych na wiele maszyn dla bardzo dużych zbiorów i operacji o dużej przepustowości.

Sharding rozwiązuje dwa problemy, których nie rozwiążą repliki:
- **dane nie mieszczą się** na jednej maszynie,
- **zapisów jest za dużo** dla jednego lidera.

Cena jest wysoka:
- Zapytania obejmujące wiele shardów (JOIN, agregacje, sortowanie całości) stają się wolne lub trzeba je
  wykonywać w aplikacji.
- Transakcje obejmujące kilka shardów są trudne i wolne.
- Zmiana liczby shardów wymaga przenoszenia danych w działającym systemie.
- Więcej maszyn to więcej awarii i trudniejsza obsługa.

Dlatego na rozmowie sharding proponuje się **po** wyczerpaniu prostszych środków i z uzasadnieniem liczbowym,
np. „10 TB danych rocznie nie zmieści się rozsądnie na jednej maszynie”.

:::quiz_single{id=kiedy-sharding}
question: "Która sytuacja jest najlepszym uzasadnieniem dla shardingu?"
options:
  - {text: "Lider nie nadąża z zapisami mimo mocnej maszyny i poprawionych zapytań, a danych przybywa kilka terabajtów miesięcznie", correct: true}
  - {text: "Odczytów jest 100 razy więcej niż zapisów i lider jest nimi przeciążony", correct: false, why: "Na nadmiar odczytów pomagają cache i repliki do odczytu, które są dużo prostsze."}
  - {text: "Jedno zapytanie raportowe trwa 30 sekund z powodu brakującego indeksu", correct: false, why: "To problem jednego zapytania. Indeks rozwiąże go bez zmiany architektury."}
explanation: "Sharding jest odpowiedzią na limit zapisu i rozmiaru danych jednej maszyny. Na wszystko inne są tańsze rozwiązania."
:::

## Klucz shardowania
**Klucz shardowania** (shard key, partition key) to pole, które decyduje, na który shard trafia rekord.
To najważniejsza decyzja w całym projekcie, bo trudno ją potem zmienić.

Dwa sposoby podziału:

**Według zakresu** (range): shard 1 trzyma klucze od A do F, shard 2 od G do M i tak dalej.
- Zaleta: wartości bliskie sobie leżą razem, więc zapytania o zakres („zamówienia z marca”) trafiają do jednego
  lub kilku shardów.
- Wada: łatwo o nierówny podział. Jeśli kluczem jest czas albo rosnący identyfikator, wszystkie nowe zapisy
  trafiają na ostatni shard, który staje się **gorącym punktem** (hot spot).

**Według skrótu** (hash): shard wybiera funkcja skrótu z klucza.
- Zaleta: równomierne rozłożenie, także dla kluczy rosnących.
- Wada: wartości bliskie sobie lądują na różnych shardach, więc zapytanie o zakres musi odpytać wszystkie.

Dokumentacja MongoDB opisuje tę samą wymianę: podział według skrótu daje bardziej równomierne rozłożenie,
zwłaszcza dla kluczy zmieniających się monotonicznie, ale zapytania zakresowe częściej trafiają do całego klastra.

Dobry klucz shardowania:
1. **Występuje w większości zapytań**, żeby zapytanie trafiało do jednego sharda.
2. **Ma wiele różnych wartości** rozłożonych w miarę równo.
3. **Nie ma wartości dominujących.** Jeśli kluczem jest identyfikator klienta, a jeden klient ma 30% danych,
   jego shard będzie przeciążony niezależnie od funkcji skrótu.

:::quiz_single{id=klucz-czas}
question: "Tabela zdarzeń jest dzielona według zakresu po kolumnie `utworzono` (czas). Co się stanie pod dużym ruchem zapisów?"
options:
  - {text: "Wszystkie nowe zapisy trafią na shard z najnowszym zakresem, a pozostałe będą stały bezczynnie", correct: true}
  - {text: "Zapisy rozłożą się równo, bo czas przyjmuje bardzo wiele różnych wartości", correct: false, why: "Wiele różnych wartości nie wystarcza. Nowe wartości są zawsze największe, więc trafiają w ten sam zakres."}
  - {text: "Zapytania o ostatnią godzinę będą musiały odpytać wszystkie shardy", correct: false, why: "Odwrotnie: przy podziale według zakresu czasu takie zapytanie trafia do jednego sharda. Problemem są zapisy."}
explanation: "Klucz rosnący monotonicznie przy podziale zakresowym tworzy gorący punkt. Rozwiązania: skrót z klucza albo klucz złożony, np. identyfikator urządzenia i czas."
:::

## Zapytania bez klucza
Przed shardami stoi **router**, który zna podział i kieruje zapytania (w MongoDB nazywa się `mongos`).
Jeśli zapytanie zawiera klucz shardowania, router wysyła je do jednego sharda.

Jeśli nie zawiera, router musi wysłać je do **wszystkich** shardów i połączyć odpowiedzi. To zapytanie
**scatter-gather** (rozrzuć i zbierz). Dokumentacja MongoDB ostrzega, że takie zapytania mogą trwać długo.
Ich latencja zależy od najwolniejszego sharda, a każde obciąża cały klaster.

Przykład: wiadomości podzielone według `id_rozmowy`.
- „Pokaż wiadomości z rozmowy 42” trafia do jednego sharda.
- „Pokaż wszystkie wiadomości wysłane przez użytkownika 7” musi odpytać wszystkie shardy.

Jeśli drugie zapytanie jest częste, potrzebujesz osobnej struktury pod nie, np. drugiej tabeli podzielonej
według nadawcy. Sharding wymusza projektowanie danych **pod zapytania**, a nie odwrotnie.

:::quiz_single{id=scatter}
question: "Zamówienia są podzielone na 16 shardów według `id_klienta`. Które zapytanie będzie najdroższe?"
options:
  - {text: "Wszystkie zamówienia o statusie „w dostawie”, bez podania klienta", correct: true}
  - {text: "Zamówienia klienta 1234 z ostatniego miesiąca", correct: false, why: "Zapytanie zawiera klucz shardowania, więc trafia do jednego sharda."}
  - {text: "Liczba zamówień klienta 1234", correct: false, why: "Wszystkie zamówienia jednego klienta leżą na jednym shardzie."}
explanation: "Bez klucza shardowania router pyta wszystkie 16 shardów i łączy wyniki. To scatter-gather."
:::

## Problem z resztą z dzielenia
Najprostszy sposób wyboru sharda: `numer = hash(klucz) % N`, gdzie N to liczba shardów. Działa dobrze,
dopóki N się nie zmienia.

Gdy dodajesz serwer (z 4 do 5), wynik zmienia się dla większości kluczy. Te dane trzeba fizycznie przenieść,
a w przypadku klastra cache prawie cały cache naraz staje się bezużyteczny, co kończy się zimnym startem.

:::code_output{id=mod-n}
question: "Kluczami są liczby od 0 do 999, a shard to `klucz % N`. Ile kluczy zmieni shard przy przejściu z 4 na 5 shardów?"
code: |
  zmienione = sum(1 for k in range(1000) if k % 4 != k % 5)
  print(zmienione)
answer: "800"
distractors: ["200", "250", "500"]
why: "Klucz zostaje na miejscu tylko wtedy, gdy reszta z dzielenia przez 4 i przez 5 jest taka sama, czyli dla 4 z każdych 20 kolejnych liczb. Przenosi się 80% danych, choć nowy serwer powinien przejąć około 20%."
:::

## Consistent hashing
**Consistent hashing** rozwiązuje ten problem. Opis poniżej jest zgodny z artykułem o Amazon Dynamo.

1. Wyniki funkcji skrótu tworzą **pierścień**: po największej wartości następuje najmniejsza.
2. Każdy serwer (węzeł) dostaje pozycję na pierścieniu, np. skrót z jego nazwy.
3. Klucz też dostaje pozycję (skrót z klucza). Należy do **pierwszego węzła napotkanego zgodnie z ruchem
   wskazówek zegara**, czyli pierwszego o pozycji większej niż pozycja klucza.

Co się dzieje przy zmianach:
- **Dodanie węzła**: nowy węzeł przejmuje tylko klucze z odcinka między swoim poprzednikiem a sobą.
  Reszta kluczy zostaje na miejscu.
- **Usunięcie węzła**: jego klucze przechodzą do następnego węzła na pierścieniu. Reszta zostaje.

Artykuł ujmuje to tak: odejście albo przybycie węzła wpływa tylko na jego bezpośrednich sąsiadów.
Średnio przenosi się około 1/N kluczy, a nie prawie wszystkie.

:::quiz_single{id=ring-usun}
question: "Na pierścieniu są węzły A, B, C, D (w tej kolejności zgodnie z ruchem wskazówek zegara). Węzeł B ulega awarii. Dokąd trafiają jego klucze?"
options:
  - {text: "Do węzła C, czyli następnego na pierścieniu", correct: true}
  - {text: "Rozkładają się równo między A, C i D", correct: false, why: "W podstawowej wersji klucz idzie do pierwszego węzła zgodnie z ruchem wskazówek zegara, więc wszystko przejmuje jeden sąsiad. Równy rozkład dają dopiero wirtualne węzły."}
  - {text: "Wszystkie klucze wszystkich węzłów są przydzielane od nowa", correct: false, why: "Tak dzieje się przy `hash % N`. Consistent hashing zmienia przydział tylko na odcinku usuniętego węzła."}
explanation: "To jednocześnie zaleta (mało danych się przenosi) i wada podstawowej wersji: cały ruch węzła B spada na jeden węzeł C."
:::

## Wirtualne węzły
Podstawowa wersja ma dwie wady opisane w artykule o Dynamo: losowe pozycje dają **nierówny podział** danych
i obciążenia, a algorytm nie uwzględnia tego, że maszyny mają różną moc.

Rozwiązanie to **wirtualne węzły** (virtual nodes): każdy serwer fizyczny dostaje wiele punktów na pierścieniu
zamiast jednego, np. 100 punktów o pozycjach liczonych ze skrótów `serwer#0`, `serwer#1` i tak dalej.

Zalety wymienione w artykule:
- Gdy węzeł staje się niedostępny, jego obciążenie rozkłada się równo na pozostałe węzły, a nie na jednego sąsiada.
- Nowy węzeł przejmuje mniej więcej równą część obciążenia od każdego z pozostałych.
- Mocniejsza maszyna może dostać więcej punktów, więc przejmie proporcjonalnie więcej danych.

Gdzie spotkasz consistent hashing: magazyny klucz-wartość w stylu Dynamo (np. Cassandra), klastry cache,
niektóre load balancery (żeby ten sam klient trafiał na ten sam serwer także po zmianie liczby serwerów).

W implementacji punkty trzyma się w posortowanej tablicy, a właściwy punkt znajduje wyszukiwaniem binarnym,
czyli w czasie O(log p) dla p punktów.

:::true_false{id=vnodes}
statement: "Wirtualne węzły zwiększają liczbę serwerów fizycznych potrzebnych do obsługi tego samego ruchu."
answer: false
why: "Wirtualne węzły to tylko dodatkowe punkty na pierścieniu przypisane do tych samych maszyn. Poprawiają równomierność podziału i sposób rozłożenia obciążenia po awarii."
:::

## Zadanie: pierścień w kodzie
Zaimplementuj pierścień z wirtualnymi węzłami. To zadanie pojawia się na rozmowach w wersji „napisz to od ręki”,
a mechanizm jest ten sam: posortowane punkty i wyszukiwanie binarne z zawinięciem.

:::task{ref=tasks/t1-pierscien-hashy}
:::

## Sprawdź się

:::match{id=podzial}
question: "Dopasuj sposób podziału do jego cechy."
explanation: "Zakres jest dobry dla zapytań zakresowych, skrót dla równomierności, a consistent hashing dla zmian liczby serwerów."
pairs:
  - {left: "Podział według zakresu", right: "bliskie klucze leżą razem, ale łatwo o gorący punkt"}
  - {left: "Podział według skrótu", right: "równomierny rozkład, ale zapytania zakresowe idą do wszystkich shardów"}
  - {left: "`hash(klucz) % N`", right: "zmiana N przenosi większość kluczy"}
  - {left: "Consistent hashing", right: "zmiana liczby węzłów przenosi około 1/N kluczy"}
:::

:::quiz_multi{id=koszty-shardingu}
question: "Które koszty wprowadza sharding?"
options:
  - {text: "Zapytania bez klucza shardowania muszą odpytać wszystkie shardy", correct: true}
  - {text: "Transakcje obejmujące kilka shardów są trudne i wolne", correct: true}
  - {text: "Zmiana liczby shardów wymaga przenoszenia danych", correct: true}
  - {text: "Każdy odczyt po kluczu shardowania jest wolniejszy niż w jednej bazie", correct: false, why: "Odczyt po kluczu trafia do jednego sharda, który ma mniej danych niż jedna wielka baza. Dochodzi tylko krok routera."}
:::

:::quiz_single{id=dominujacy}
question: "Platforma dla firm dzieli dane według skrótu z `id_firmy`. Jedna firma generuje 40% całego ruchu. Co się stanie?"
options:
  - {text: "Shard tej firmy będzie przeciążony, bo wszystkie jej dane mają ten sam klucz i trafiają w to samo miejsce", correct: true}
  - {text: "Funkcja skrótu rozłoży dane tej firmy równo na wszystkie shardy", correct: false, why: "Funkcja skrótu rozkłada równo różne klucze. Ten sam klucz zawsze daje ten sam shard."}
  - {text: "Nic, bo consistent hashing wyrównuje obciążenie", correct: false, why: "Consistent hashing ogranicza przenoszenie danych przy zmianie liczby węzłów. Nie rozdziela danych o jednym kluczu."}
explanation: "Dominująca wartość klucza tworzy gorący shard. Rozwiązania: klucz złożony (np. firma i identyfikator dokumentu) albo wydzielenie największych klientów na osobne shardy."
:::

:::cloze{id=ring-cloze}
text: "W consistent hashing klucz należy do pierwszego węzła napotkanego na pierścieniu zgodnie z ruchem {{c1::wskazówek zegara}}. Po dodaniu węzła przenosi się średnio około {{c2::1/N}} kluczy."
accept: {c1: ["wskazowek zegara", "zegara"], c2: ["1 / N", "jedna N-ta", "1/n"]}
explanation: "Dlatego dodanie jednego serwera do klastra cache nie unieważnia całego cache, tylko jego niewielką część."
:::

:::flashcard{id=dobry-klucz}
front: "Trzy cechy dobrego klucza shardowania"
back: "1) Występuje w większości zapytań, więc zapytanie trafia do jednego sharda. 2) Ma wiele różnych wartości rozłożonych w miarę równo. 3) Nie ma wartości dominujących ani rosnących monotonicznie przy podziale zakresowym (gorący punkt)."
:::
