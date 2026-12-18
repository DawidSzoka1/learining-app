---
id: sd05-rozmowa-system-design.l02
title: "Przykład 1: skracacz URL krok po kroku"
estimated_minutes: 45
objectives:
  - "Przechodzę przez cały plan rozmowy na przykładzie skracacza linków"
  - "Porównuję sposoby generowania krótkich kodów: licznik z base62, skrót, losowanie"
  - "Dobieram długość kodu, bazę danych i cache do wymagań i uzasadniam to liczbami"
  - "Wyjaśniam różnicę między przekierowaniem 301 i 302 i jej skutki dla systemu"
sources:
  - title: "Hello Interview: Design a URL Shortener (Bitly)"
    url: "https://www.hellointerview.com/learn/system-design/problem-breakdowns/bitly"
    kind: article
  - title: "System Design Primer"
    url: "https://github.com/donnemartin/system-design-primer"
    kind: article
  - title: "MDN: Redirections in HTTP"
    url: "https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Redirections"
    kind: docs
---
## Krok 1: wymagania
Polecenie: „Zaprojektuj skracacz linków, taki jak Bitly”. Liczby w tej lekcji to **założenia przyjęte do
ćwiczenia**. Na rozmowie uzgadniasz je z rekruterem.

**Funkcjonalne** (po pytaniach doprecyzowujących):
1. Użytkownik podaje długi adres i dostaje krótki.
2. Otwarcie krótkiego adresu przekierowuje na długi.
3. Opcjonalnie: własny alias i data wygaśnięcia.

Poza zakresem (mówisz to na głos): konta użytkowników, statystyki kliknięć.

**Niefunkcjonalne:**
- Każdy krótki kod wskazuje dokładnie jeden długi adres (unikalność).
- Przekierowanie jest szybkie: p99 poniżej 100 ms.
- Przekierowania mają wysoką dostępność. Niedziałający skracacz psuje każdy link, który ktokolwiek
  kiedykolwiek udostępnił.
- Odczytów jest dużo więcej niż zapisów.

Już z tej listy widać kształt systemu: to serwis **zdominowany przez odczyt** jednego rekordu po kluczu.
Cała reszta projektu będzie temu podporządkowana.

## Krok 2: szybkie liczby
Tu liczby zmieniają projekt (długość kodu, rozmiar bazy), więc warto je policzyć.

Założenia: 100 mln nowych linków miesięcznie, 100 przekierowań na każdy utworzony link, rekord zajmuje
około 500 bajtów, linki trzymamy 5 lat.

- **Zapisy:** 100 mln / (30 × 86 400 s) to około 40 na sekundę.
- **Odczyty:** 100 razy więcej, czyli około 4000 na sekundę średnio. W szczycie kilka razy więcej.
- **Liczba rekordów:** 100 mln × 12 × 5 = 6 mld.
- **Dane:** 6 mld × 500 B = 3 TB przez 5 lat.

Wnioski:
- 40 zapisów na sekundę to mało. Zapis nie jest problemem.
- Kilka tysięcy odczytów na sekundę po kluczu to dużo, ale każdy odczyt jest prosty. Cache załatwi większość.
- 3 TB to dużo dla jednej maszyny, ale przybywa powoli. Na start jedna baza z replikami, a sharding po kodzie
  jest prosty do dodania później, bo każde zapytanie zawiera klucz.

:::code_output{id=zapisy-na-sek}
question: "Co wypisze kod liczący średnią liczbę zapisów na sekundę przy 100 mln nowych linków miesięcznie?"
code: |
  nowe_miesiecznie = 100_000_000
  sekundy = 30 * 86_400
  print(round(nowe_miesiecznie / sekundy))
answer: "39"
distractors: ["1157", "3858", "4"]
why: "Miesiąc to około 2,6 mln sekund, więc 100 mln zapisów daje niecałe 40 na sekundę. Duże liczby miesięczne często okazują się skromne po przeliczeniu na sekundy."
:::

## Kroki 3 i 4: encje, API i prosty projekt
Encja jest jedna: **Link** (krótki kod, długi adres, data utworzenia, opcjonalna data wygaśnięcia).

```
POST /urls
  { "long_url": "...", "custom_alias": "...?", "expires_at": "...?" }
  -> 201 { "short_url": "https://sho.rt/aZ3k9Qx" }

GET /{short_code}
  -> 302, nagłówek Location: <długi adres>
  -> 404, gdy kodu nie ma; 410, gdy link wygasł
```

Walidacja przy tworzeniu: czy adres jest poprawny i czy alias nie jest zajęty.

**Prosty projekt** to trzy elementy: klient, serwer aplikacji, baza danych.

**Tworzenie:** serwer sprawdza adres, generuje kod, zapisuje wiersz `(kod, długi adres, ...)`, zwraca krótki adres.

**Przekierowanie:** serwer szuka kodu w bazie (klucz główny, więc wyszukanie przez indeks), zwraca
przekierowanie z nagłówkiem `Location`.

To już działa. Dwa pytania, które rekruter zada na pewno: **jak powstaje kod** i **jak to wytrzyma ruch**.

## Jak generować kod
Kod składa się ze znaków `0-9`, `a-z`, `A-Z`, czyli z 62 różnych znaków (**base62**). Kod o długości 7 daje
62 do potęgi 7, czyli około 3,5 biliona możliwości. Przy 6 mld linków wykorzystasz niecałe 0,2% tej przestrzeni.

Trzy podejścia:

**1. Licznik i base62.** Każdy nowy link dostaje kolejny numer (1, 2, 3, …), a kod to ten numer zapisany
w systemie o podstawie 62.
- Zaleta: **brak kolizji** z definicji, kody są krótkie.
- Wada 1: licznik musi być wspólny dla wszystkich serwerów. Rozwiązanie: serwer pobiera z centralnego
  licznika cały **zakres** numerów (np. tysiąc naraz) i rozdaje je lokalnie.
- Wada 2: kody są przewidywalne. Znając `abc`, zgadniesz następny. Jeśli to problem, numer się miesza
  odwracalną funkcją przed zakodowaniem.

**2. Skrót z długiego adresu.** Liczysz skrót (np. SHA-256) z adresu i bierzesz pierwsze 7 znaków po zakodowaniu.
- Zaleta: nie potrzeba wspólnego licznika; ten sam adres daje ten sam kod.
- Wada: obcięty skrót **może się powtórzyć** dla różnych adresów. Potrzebne jest ograniczenie unikalności
  w bazie i ponowna próba z innym dodatkiem (salt) przy kolizji.

**3. Losowy kod.** Losujesz 7 znaków.
- Zaleta: prostota, kody nieprzewidywalne.
- Wada: ta sama co wyżej. Kolizje są rzadkie, ale trzeba je obsłużyć przez unikalność w bazie i ponowienie.

Na rozmowie przedstaw co najmniej dwa podejścia i wybierz jedno z uzasadnieniem. Częsty wybór to licznik
z base62: brak kolizji to jedno zmartwienie mniej, a przy 40 zapisach na sekundę licznik nie jest wąskim gardłem.

Własne aliasy trzymaj tak, żeby nie mogły zderzyć się z kodami generowanymi, np. w osobnej przestrzeni nazw.

:::code_output{id=base62-kod}
question: "Co wypisze ten kod zamieniający numer linku na base62?"
code: |
  A = ("0123456789abcdefghijklmnopqrstuvwxyz"
       "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
  n = 125
  kod = ""
  while n > 0:
      n, r = divmod(n, 62)
      kod = A[r] + kod
  print(kod)
answer: "21"
distractors: ["12", "2,1", "cb"]
why: "125 = 2 × 62 + 1. Pierwsza reszta (1) to ostatnia cyfra, druga (2) to pierwsza. Znaki o wartościach 2 i 1 to po prostu cyfry `2` i `1`."
:::

:::quiz_single{id=dlugosc-kodu}
question: "Planujesz 6 mld linków. Ile różnych kodów daje alfabet 62 znaków przy długości 5 i czy to wystarczy?"
options:
  - {text: "Około 916 mln, czyli za mało; potrzeba co najmniej 6 znaków (około 57 mld)", correct: true}
  - {text: "Około 916 mln, czyli wystarczy z zapasem", correct: false, why: "916 mln to mniej niż 6 mld potrzebnych kodów."}
  - {text: "Około 3,5 biliona, czyli wystarczy", correct: false, why: "3,5 biliona to 62 do potęgi 7, a nie 5."}
explanation: "62 do potęgi 5 to około 916 mln, do potęgi 6 około 57 mld, do potęgi 7 około 3,5 biliona. Siedem znaków daje duży zapas i utrudnia zgadywanie kodów."
:::

:::quiz_single{id=kolizje}
question: "Wybierasz kod jako pierwsze 7 znaków skrótu z adresu. Co musisz dodać, żeby system był poprawny?"
options:
  - {text: "Ograniczenie unikalności na kolumnie z kodem i ponowną próbę z innym dodatkiem, gdy zapis się nie powiedzie", correct: true}
  - {text: "Nic, funkcje skrótu kryptograficznego nie mają kolizji", correct: false, why: "Pełny skrót ma kolizje skrajnie mało prawdopodobne, ale obcięcie do 7 znaków zostawia tylko około 3,5 biliona wartości i kolizje stają się realne."}
  - {text: "Dłuższy TTL w cache", correct: false, why: "Cache nie ma związku z unikalnością kodów."}
explanation: "Bez ograniczenia unikalności dwa różne adresy mogłyby dostać ten sam kod i jeden link zacząłby prowadzić w złe miejsce."
:::

## Zadanie: base62 w kodzie
Zamiana numeru na kod i z powrotem to kilka linii, które warto umieć napisać bez zastanowienia.

:::task{ref=tasks/t1-base62}
:::

## Baza danych
Wzorzec dostępu jest najprostszy z możliwych: zapis jednego wiersza i odczyt jednego wiersza po kluczu.
Nie ma JOIN-ów ani transakcji obejmujących wiele wierszy.

To znaczy, że pasuje prawie każda baza. Dobra odpowiedź na rozmowie brzmi: „Wzorzec dostępu to klucz-wartość,
zapisów jest mało. Wezmę PostgreSQL, bo jest prosty w utrzymaniu, ma ograniczenie unikalności i wystarczy
na długo. Gdyby dane przerosły jedną maszynę, podzielę je według skrótu z kodu; każde zapytanie zawiera kod,
więc trafia do jednego sharda”. Opracowanie Hello Interview dochodzi do podobnego wniosku: przy małej liczbie
zapisów i umiarkowanym rozmiarze danych sprawdzi się większość baz.

Schemat:

| Kolumna | Uwagi |
|---|---|
| `short_code` | klucz główny (unikalny, z indeksem) |
| `long_url` | długi adres |
| `created_at` | data utworzenia |
| `expires_at` | opcjonalnie |

Dostępność: repliki bazy. Odczyty przekierowań mogą iść z replik. Opóźnienie replikacji jest tu prawie
nieszkodliwe: link staje się widoczny ułamek sekundy po utworzeniu, a potem się nie zmienia.

## Skalowanie odczytu: cache i przekierowania
Odczyt jest na ścieżce krytycznej, więc dostaje cache.

**Cache-aside w Redisie:** klucz to kod, wartość to długi adres. Brak w cache oznacza odczyt z bazy i zapis
do cache. Dane linku nie zmieniają się po utworzeniu, więc inwalidacja prawie nie istnieje i hit ratio będzie
wysokie. TTL w cache nie powinien być dłuższy niż czas do wygaśnięcia linku. Polityka eviction: LRU.
Warto też cache'ować odpowiedź „nie ma takiego kodu” z krótkim TTL (negative caching), bo boty odpytują
losowe kody.

**301 czy 302?** To klasyczne pytanie do tego zadania.
- **301** (Moved Permanently) to przekierowanie trwałe. Przeglądarka może je zapamiętać i następnym razem
  pójść od razu pod długi adres, **z pominięciem Twojego serwera**.
- **302** (Found) to przekierowanie tymczasowe. Przeglądarka domyślnie go nie zapamiętuje, więc każde
  kliknięcie trafia do Ciebie.

Kompromis: 301 zmniejsza ruch, ale tracisz kontrolę. Nie policzysz kliknięć i nie zmienisz ani nie
wyłączysz linku u użytkowników, którzy mają go w cache przeglądarki. 302 daje pełną kontrolę kosztem
większego ruchu. Jeśli linki mogą wygasać albo planujesz statystyki, wybierz 302; taki wybór rekomenduje
też opracowanie Hello Interview.

**Serwery aplikacji** są bezstanowe, więc stawiasz ich kilka za load balancerem.

:::quiz_single{id=301-302}
question: "Linki mogą wygasać, a w przyszłości mają być liczone kliknięcia. Który kod odpowiedzi wybierasz dla przekierowania?"
options:
  - {text: "302, bo przeglądarka nie zapamiętuje go domyślnie i każde kliknięcie trafia do serwera", correct: true}
  - {text: "301, bo zmniejsza ruch na serwerach", correct: false, why: "Zmniejsza, ale przeglądarka może zapamiętać przekierowanie i pomijać serwer: kliknięcia nie będą liczone, a wygaśnięcie linku nie zadziała u tych użytkowników."}
  - {text: "200 z długim adresem w treści odpowiedzi", correct: false, why: "Przeglądarka nie przekieruje użytkownika automatycznie. Do tego służą kody 3xx i nagłówek `Location`."}
:::

:::quiz_single{id=cache-linki}
question: "Dlaczego cache sprawdza się w skracaczu linków wyjątkowo dobrze?"
options:
  - {text: "Odczytów jest dużo więcej niż zapisów, a link po utworzeniu się nie zmienia, więc prawie nie ma inwalidacji", correct: true}
  - {text: "Bo zapisów jest bardzo dużo i cache je przyspiesza", correct: false, why: "Zapisów jest mało (około 40 na sekundę w naszych założeniach) i cache-aside ich nie przyspiesza."}
  - {text: "Bo każdy link jest otwierany dokładnie raz", correct: false, why: "Wtedy cache byłby bezużyteczny. Cache pomaga, bo popularne linki są otwierane wielokrotnie."}
:::

## Awarie i podsumowanie
Przejdź na głos przez awarie każdego elementu:
- **Pada serwer aplikacji:** load balancer przestaje kierować do niego ruch. Serwery są bezstanowe, więc nic nie ginie.
- **Pada Redis:** odczyty idą do bazy. Trzeba sprawdzić, czy baza z replikami wytrzyma ruch bez cache,
  i pamiętać o zimnym starcie po powrocie Redisa.
- **Pada lider bazy:** tworzenie linków nie działa do czasu awansu repliki, ale przekierowania (odczyty z replik
  i z cache) działają dalej. To dobrze: najważniejsze wymaganie to dostępność przekierowań.
- **Pada usługa licznika:** serwery mają jeszcze nierozdane numery z pobranych zakresów, więc przez chwilę
  mogą tworzyć linki. Po restarcie serwera jego niewykorzystane numery przepadają, co jest nieszkodliwe:
  numerów jest pod dostatkiem, a kody nie muszą być ciągłe.

Na koniec wróć do wymagań: unikalność (licznik albo ograniczenie w bazie), szybkie przekierowanie (cache),
dostępność odczytu (repliki, cache, wiele serwerów), przewaga odczytów (cały projekt jest pod nią ułożony).

## Sprawdź się

:::order{id=przekierowanie}
question: "Ułóż kroki obsługi przekierowania, gdy kodu nie ma jeszcze w cache."
explanation: "To cache-aside z modułu o cache, zastosowany do pary kod → długi adres."
steps:
  - "Klient wysyła GET z krótkim kodem, load balancer wybiera serwer aplikacji"
  - "Serwer pyta Redis o kod i dostaje brak"
  - "Serwer czyta wiersz z bazy po kluczu głównym"
  - "Serwer zapisuje parę kod → długi adres w Redisie z TTL"
  - "Serwer zwraca 302 z nagłówkiem Location"
:::

:::quiz_multi{id=licznik}
question: "Co jest prawdą o generowaniu kodów z globalnego licznika zapisanego w base62?"
options:
  - {text: "Nie ma kolizji, bo każdy numer jest wydawany raz", correct: true}
  - {text: "Kolejne kody są przewidywalne, chyba że numer zostanie dodatkowo przemieszany", correct: true}
  - {text: "Serwery mogą pobierać całe zakresy numerów, żeby nie pytać licznika przy każdym linku", correct: true}
  - {text: "Ten sam długi adres zawsze dostaje ten sam kod", correct: false, why: "Licznik nie patrzy na adres. Tę własność ma podejście ze skrótem z adresu."}
:::

:::true_false{id=sharding-url}
statement: "Gdyby dane skracacza trzeba było podzielić na shardy, kod linku byłby dobrym kluczem shardowania."
answer: true
why: "Każde zapytanie o przekierowanie zawiera kod, więc trafia do jednego sharda, a kody mają bardzo wiele różnych wartości. Przy kodach z licznika dzieli się według skrótu z kodu, żeby uniknąć gorącego punktu."
:::

:::quiz_single{id=lider-pada}
question: "Lider bazy danych skracacza ulega awarii, repliki i cache działają. Co widzą użytkownicy do czasu awansu repliki?"
options:
  - {text: "Przekierowania działają, a tworzenie nowych linków kończy się błędem", correct: true}
  - {text: "Nic nie działa", correct: false, why: "Przekierowania to odczyty, które obsłużą repliki i cache."}
  - {text: "Tworzenie linków działa, a przekierowania nie", correct: false, why: "Odwrotnie: zapisy wymagają lidera, odczyty nie."}
explanation: "Projekt celowo chroni operację ważniejszą dla użytkowników. To przykład świadomego wyboru: dostępność odczytu jest ważniejsza niż dostępność zapisu."
:::

:::cloze{id=base62-cloze}
text: "Alfabet z cyfr oraz małych i wielkich liter ma {{c1::62}} znaki. Kod o długości 7 daje 62 do potęgi 7, czyli około 3,5 {{c2::biliona}} możliwości."
accept: {c1: ["sześćdziesiąt dwa"], c2: ["bilionów", "biliony", "bln"]}
explanation: "10 cyfr + 26 małych liter + 26 wielkich liter = 62. Polski bilion to 10 do potęgi 12 (po angielsku trillion)."
:::

:::flashcard{id=trzy-podejscia}
front: "Trzy sposoby generowania krótkiego kodu i ich główna wada"
back: "1) Licznik + base62: bez kolizji, ale potrzebny wspólny licznik (rozdawanie zakresów) i kody są przewidywalne. 2) Skrót z adresu, obcięty: bez licznika, ale możliwe kolizje. 3) Losowy kod: prosty i nieprzewidywalny, ale możliwe kolizje. Przy 2 i 3: unikalność w bazie i ponowna próba."
:::
