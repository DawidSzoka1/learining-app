---
id: sd02-cache-cdn.l01
title: "Cache: strategie odczytu i zapisu, TTL, inwalidacja"
estimated_minutes: 40
objectives:
  - "Wiem, kiedy cache ma sens, i umiem policzyć jego wpływ na latencję"
  - "Opisuję cache-aside krok po kroku i znam jego wyścig z nieaktualnymi danymi"
  - "Odróżniam cache-aside, read-through, write-through i write-behind"
  - "Dobieram TTL i sposób inwalidacji do wymagań dotyczących świeżości danych"
sources:
  - title: "AWS Builders' Library: Caching challenges and strategies"
    url: "https://aws.amazon.com/builders-library/caching-challenges-and-strategies/"
    kind: article
  - title: "System Design Primer: cache, cache update strategies"
    url: "https://github.com/donnemartin/system-design-primer"
    kind: article
---
## Po co cache
**Cache** (pamięć podręczna) to szybki magazyn z kopią danych, których zdobycie jest drogie: wynik wolnego
zapytania do bazy, odpowiedź innego serwisu, wyrenderowany fragment strony.

Cache ma sens, gdy spełnione są trzy warunki:
1. Dane czyta się dużo częściej, niż zmienia.
2. Te same dane są potrzebne wielokrotnie (niewielka część kluczy odpowiada za większość ruchu).
3. Można zaakceptować, że kopia przez chwilę jest nieaktualna, albo da się ją niezawodnie unieważniać.

Podstawowa miara to **hit ratio**: jaki procent odczytów znalazł dane w cache (cache hit). Reszta to
**cache miss** i wtedy płacisz pełną cenę plus koszt sprawdzenia cache.

Przykład rachunku: odczyt z cache trwa 1 ms, zapytanie do bazy 20 ms, hit ratio wynosi 90%. Średni czas to
0,9 × 1 + 0,1 × (1 + 20) = 3 ms zamiast 20 ms. Równie ważne: do bazy trafia tylko 10% odczytów.

Cache to nie darmowy zysk. Dochodzi nowy element, który może paść, oraz najtrudniejszy problem: dane w cache
mogą różnić się od danych w bazie.

:::code_output{id=hit-ratio}
question: "Cache odpowiada w 1 ms, baza w 20 ms. Co wypisze kod liczący średni czas odczytu przy hit ratio 50%?"
code: |
  hit = 0.5
  sredni = hit * 1 + (1 - hit) * (1 + 20)
  print(sredni)
answer: "11.0"
distractors: ["10.5", "3.0", "20.0"]
why: "Połowa odczytów kosztuje 1 ms, a połowa 21 ms (nieudane sprawdzenie cache i potem baza). Przy niskim hit ratio zysk jest mały, a złożoność zostaje."
:::

## Gdzie stoi cache
Cache może działać na kilku poziomach, często naraz:

- **Przeglądarka** trzyma pliki i odpowiedzi zgodnie z nagłówkami HTTP.
- **CDN** trzyma kopie blisko użytkowników (druga lekcja tego modułu).
- **Cache w pamięci procesu** aplikacji, np. słownik albo `functools.lru_cache`. Najszybszy, bez sieci, ale
  każdy serwer ma własną kopię, więc serwery mogą widzieć różne dane, a po restarcie cache jest pusty.
- **Cache zewnętrzny**, wspólny dla wszystkich serwerów: Redis albo Memcached. Wszystkie serwery widzą to samo
  i restart aplikacji nie czyści cache. Ceną jest zapytanie sieciowe i kolejna usługa do utrzymania.

Artykuł z Amazon Builders' Library opisuje tę samą parę: cache lokalny nie wymaga żadnej dodatkowej operacji,
ale powoduje niespójność między serwerami i problem zimnego startu; cache zewnętrzny to rozwiązuje, ale jest
kolejną flotą maszyn, która może ulec awarii.

:::quiz_single{id=lokalny-zewnetrzny}
question: "Masz 30 serwerów aplikacji. Po zmianie ceny produktu część użytkowników przez kilka minut widzi starą cenę, a część nową, zależnie od odświeżenia strony. Jaka jest najbardziej prawdopodobna przyczyna?"
options:
  - {text: "Każdy serwer ma własny cache w pamięci procesu i odświeża go w innym momencie", correct: true}
  - {text: "Wspólny Redis zwraca różne wartości dla tego samego klucza", correct: false, why: "Wspólny cache daje wszystkim serwerom tę samą wartość. Niespójność między serwerami to cecha cache lokalnego."}
  - {text: "Load balancer używa round robin", correct: false, why: "Round robin tylko ujawnia problem, bo kolejne zapytania trafiają na różne serwery. Źródłem są osobne kopie danych."}
explanation: "Cache lokalny jest najszybszy, ale każdy serwer ma własną wersję prawdy. Jeśli spójność między serwerami jest ważna, używa się cache wspólnego albo krótkiego TTL."
:::

## Cache-aside
Najczęstsza strategia. Nazywa się **cache-aside** (cache „obok”) albo lazy loading, bo aplikacja sama obsługuje
i cache, i bazę, a dane trafiają do cache dopiero wtedy, gdy ktoś o nie zapyta.

**Odczyt:**
1. Aplikacja pyta cache o klucz.
2. Jeśli jest (hit): zwraca wartość.
3. Jeśli nie ma (miss): czyta z bazy, zapisuje do cache z TTL i zwraca wartość.

**Zapis:**
1. Aplikacja zapisuje do bazy.
2. Aplikacja **usuwa** klucz z cache. Następny odczyt załaduje świeżą wartość.

```python
def pobierz_profil(user_id):
    klucz = f"profil:{user_id}"
    profil = cache.get(klucz)
    if profil is None:
        profil = baza.pobierz_profil(user_id)
        cache.set(klucz, profil, ttl=300)
    return profil

def zmien_profil(user_id, dane):
    baza.zapisz_profil(user_id, dane)
    cache.delete(f"profil:{user_id}")
```

Zalety: w cache jest tylko to, o co ktoś pytał, a awaria cache nie zatrzymuje serwisu (aplikacja może czytać
z bazy, o ile baza wytrzyma ruch). Wady: pierwszy odczyt każdego klucza jest wolny, a logika cache jest
w kodzie aplikacji.

:::order{id=cache-aside-odczyt}
question: "Ułóż kroki odczytu w cache-aside, gdy klucza nie ma w cache."
steps:
  - "Aplikacja pyta cache o klucz i dostaje brak (miss)"
  - "Aplikacja czyta wartość z bazy danych"
  - "Aplikacja zapisuje wartość do cache z TTL"
  - "Aplikacja zwraca wartość użytkownikowi"
explanation: "W cache-aside to aplikacja, a nie cache, idzie do bazy po brakującą wartość i sama wstawia ją do cache z TTL. Dzięki temu w cache lądują tylko dane, o które ktoś zapytał."
:::

## Dlaczego usuwać, a nie nadpisywać, i jaki wyścig zostaje
Przy zapisie kusi, żeby od razu wstawić nową wartość do cache. Problem: dwa równoległe zapisy A i B mogą
trafić do bazy w kolejności A, B, a do cache w kolejności B, A. W bazie zostaje B, w cache A i nic tego
nie naprawi do wygaśnięcia klucza. Usunięcie klucza nie ma tego problemu, bo nie niesie wartości.

Usuwanie też nie jest doskonałe. Zostaje rzadszy wyścig:
1. Czytelnik nie znajduje klucza w cache i czyta z bazy **starą** wartość.
2. Pisarz zapisuje nową wartość do bazy i usuwa klucz z cache (którego i tak tam nie ma).
3. Czytelnik zapisuje do cache starą wartość, którą odczytał w kroku 1.

W cache zostaje nieaktualna wartość. Dlatego **klucze prawie zawsze dostają TTL**: nawet jeśli coś pójdzie źle,
błąd sam zniknie po określonym czasie.

:::quiz_single{id=delete-vs-set}
question: "Dlaczego w cache-aside przy zapisie zwykle usuwa się klucz z cache, zamiast wstawiać nową wartość?"
options:
  - {text: "Bo dwa równoległe zapisy mogą wstawić wartości do cache w innej kolejności niż do bazy i w cache zostanie stara", correct: true}
  - {text: "Bo operacja usunięcia jest szybsza od wstawienia", correct: false, why: "Obie operacje są podobnie szybkie. Powodem jest poprawność przy równoległych zapisach."}
  - {text: "Bo po usunięciu cache nigdy nie może zawierać nieaktualnych danych", correct: false, why: "Może: zostaje wyścig między odczytem, który trafił na brak klucza, a zapisem. Dlatego klucze dostają TTL."}
explanation: "Usunięcie jest bezpieczniejsze, bo nie niesie wartości, więc kolejność dwóch usunięć nie ma znaczenia. Nie eliminuje to wszystkich wyścigów, tylko najczęstszy."
:::

## Read-through, write-through, write-behind
Trzy inne strategie, o które pytają na rozmowach:

- **Read-through**: aplikacja rozmawia tylko z cache, a cache sam czyta z bazy przy braku klucza. Logika jest
  ta sama co w cache-aside, ale schowana w warstwie cache albo w bibliotece.
- **Write-through**: zapis idzie do cache, a cache synchronicznie zapisuje do bazy, zanim potwierdzi operację.
  Dane w cache są świeże zaraz po zapisie, ale każdy zapis jest wolniejszy, a w cache lądują też dane, których
  nikt nie przeczyta.
- **Write-behind** (write-back): zapis idzie do cache i jest od razu potwierdzany, a do bazy trafia później,
  asynchronicznie, często paczkami. Zapisy są bardzo szybkie, ale **awaria cache przed zapisem do bazy oznacza
  utratę danych**.

Builders' Library dzieli to podobnie: cache „inline” (read-through i write-through, wbudowany w dostęp do
danych) i cache „side” (obsługiwany przez kod aplikacji).

Na rozmowie domyślnym wyborem jest cache-aside z TTL. Inne strategie proponuj z uzasadnieniem, np.
write-behind dla liczników wyświetleń, gdzie utrata kilku sekund danych jest akceptowalna.

:::match{id=strategie}
question: "Dopasuj strategię do jej cechy."
pairs:
  - {left: "Cache-aside", right: "aplikacja sama czyta z bazy przy braku klucza i wstawia wynik do cache"}
  - {left: "Read-through", right: "cache sam czyta z bazy przy braku klucza"}
  - {left: "Write-through", right: "zapis potwierdzony dopiero po synchronicznym zapisie do bazy przez cache"}
  - {left: "Write-behind", right: "zapis potwierdzony od razu, do bazy trafia później"}
explanation: "Cache-aside i read-through różnią się tylko tym, kto czyta z bazy przy braku klucza. Write-through i write-behind różnią się momentem zapisu do bazy: przed potwierdzeniem (wolniej, bezpiecznie) albo po (szybko, ryzyko utraty danych)."
:::

:::quiz_single{id=write-behind}
question: "System płatności ma zapisywać saldo konta. Kolega proponuje write-behind, bo zapisy będą szybkie. Jaki jest główny zarzut?"
options:
  - {text: "Awaria cache przed zapisem do bazy oznacza utratę potwierdzonych operacji", correct: true}
  - {text: "Write-behind spowalnia odczyty", correct: false, why: "Odczyty z cache pozostają szybkie. Problemem jest trwałość zapisów."}
  - {text: "Write-behind nie działa z Redisem", correct: false, why: "To wzorzec, a nie cecha konkretnego narzędzia. Problemem jest ryzyko utraty danych."}
explanation: "Write-behind potwierdza zapis, zanim dane są trwale zapisane. Dla pieniędzy to niedopuszczalne, dla liczników wyświetleń zwykle tak."
:::

## TTL
**TTL** (time to live) to czas, po którym klucz wygasa. To najprostsza forma dbania o świeżość: nie musisz
wiedzieć, kiedy dane się zmieniły, bo każda kopia żyje ograniczony czas.

Dobór TTL to kompromis:
- **Krótki TTL**: świeższe dane, ale niższe hit ratio i więcej ruchu do bazy.
- **Długi TTL**: wyższe hit ratio, ale dłużej widać nieaktualne dane, jeśli inwalidacja zawiedzie.

Pytanie, które warto zadać rekruterowi: „jak długo użytkownik może widzieć nieaktualne dane?”. Dla listy
najpopularniejszych artykułów kilka minut nie szkodzi. Dla stanu magazynu przy zakupie może szkodzić.

Dwa pomysły z Builders' Library, które robią wrażenie na rozmowie:
- **Miękki i twardy TTL**: po miękkim TTL aplikacja próbuje odświeżyć dane, ale jeśli źródło nie odpowiada,
  dalej podaje starą wartość aż do twardego TTL. Dzięki temu chwilowa awaria źródła nie jest widoczna.
- **Negative caching**: zapisywanie w cache także odpowiedzi „nie ma” albo „błąd”, z własnym, zwykle krótkim
  TTL. Bez tego każde zapytanie o nieistniejący zasób trafia do bazy.

:::quiz_single{id=negative}
question: "Boty odpytują API o tysiące nieistniejących identyfikatorów produktów. Każde takie zapytanie kończy się zapytaniem do bazy, choć produkty są cache'owane. Co pomoże?"
options:
  - {text: "Zapisywanie w cache także wyniku „nie istnieje”, z krótkim TTL", correct: true}
  - {text: "Wydłużenie TTL istniejących produktów", correct: false, why: "Problemem są klucze, których w ogóle nie ma w cache, bo nie ma czego zapisać. TTL istniejących produktów tego nie zmienia."}
  - {text: "Przejście z cache-aside na write-through", correct: false, why: "Write-through dotyczy zapisów. Nieistniejących produktów nikt nie zapisuje."}
explanation: "To negative caching. Krótki TTL jest ważny, żeby produkt dodany chwilę później nie był długo zgłaszany jako nieistniejący."
:::

## Inwalidacja
**Inwalidacja** (invalidation) to usunięcie albo oznaczenie kopii jako nieważnej, gdy zmieniły się dane źródłowe.
Sposoby, od najprostszego:

1. **Samo TTL**: nic nie unieważniasz, czekasz na wygaśnięcie. Wystarcza, gdy krótka nieaktualność jest
   akceptowalna.
2. **Usunięcie klucza przy zapisie** (jak w cache-aside) plus TTL jako zabezpieczenie.
3. **Klucze z wersją**: zamiast unieważniać, zmieniasz nazwę klucza, np. `profil:42:v7`. Stare wersje same
   wygasną. Sprawdza się przy plikach statycznych i przy danych pochodnych.

Trudność rośnie, gdy jedna zmiana wpływa na wiele kluczy. Zmiana nazwy użytkownika unieważnia jego profil,
ale też każdą zapisaną w cache listę komentarzy, na której ta nazwa występuje. Dlatego cache'uje się raczej małe,
dobrze określone obiekty, a listy składa z nich albo daje im krótki TTL.

## Sprawdź się

:::quiz_multi{id=kiedy-cache}
question: "Które dane są dobrymi kandydatami do cache?"
options:
  - {text: "Strona produktu czytana tysiące razy na godzinę i zmieniana raz dziennie", correct: true}
  - {text: "Wynik kosztownego zapytania z rankingiem, który może być nieaktualny o minutę", correct: true}
  - {text: "Unikalny raport generowany raz dla każdego zapytania i nigdy nieczytany ponownie", correct: false, why: "Każdy klucz byłby czytany raz, więc hit ratio byłoby bliskie zera."}
  - {text: "Dane zmieniane częściej, niż są czytane", correct: false, why: "Każda zmiana unieważnia kopię, zanim ktoś ją przeczyta. Cache tylko dodaje pracy."}
:::

:::true_false{id=cache-awaria}
statement: "Jeśli serwis działa poprawnie dzięki cache, to awaria cache nie może spowodować awarii bazy danych."
answer: false
why: "Gdy cache znika, cały ruch trafia do bazy, która mogła być zaplanowana tylko na ułamek odczytów. Builders' Library nazywa to uzależnieniem serwisu od cache: trzeba wiedzieć, co się stanie, gdy cache będzie pusty lub niedostępny."
:::

:::cloze{id=ttl-cloze}
text: "Czas, po którym klucz w cache wygasa, to {{c1::TTL}}. Procent odczytów obsłużonych z cache to {{c2::hit ratio}}."
accept: {c1: ["ttl", "time to live"], c2: ["hit rate", "cache hit ratio", "współczynnik trafień"]}
explanation: "Krótszy TTL daje świeższe dane, ale zwykle obniża hit ratio."
:::

:::quiz_single{id=wyscig}
question: "Mimo usuwania klucza przy każdym zapisie w cache czasem zostaje stara wartość. Który scenariusz to wyjaśnia?"
options:
  - {text: "Czytelnik odczytał starą wartość z bazy przed zapisem, a wstawił ją do cache już po tym, jak pisarz usunął klucz", correct: true}
  - {text: "Usunięcie klucza z cache zawsze działa z opóźnieniem równym TTL", correct: false, why: "Usunięcie działa od razu. Problemem jest przeplot operacji czytelnika i pisarza."}
  - {text: "Baza danych zwraca losowo stare wersje wierszy", correct: false, why: "Baza zwróciła poprawną wartość w chwili odczytu. Wartość zestarzała się, zanim trafiła do cache."}
explanation: "Ten wyścig jest rzadki, ale realny. TTL ogranicza czas, przez jaki błędna wartość zostaje w cache."
:::

:::flashcard{id=miekki-twardy}
front: "Miękki i twardy TTL: o co chodzi?"
back: "Po miękkim TTL aplikacja próbuje odświeżyć wartość. Jeśli źródło nie odpowiada, nadal podaje starą wartość, aż minie twardy TTL. Chwilowa awaria źródła nie jest wtedy widoczna dla użytkowników."
:::

:::flashcard{id=trzy-warunki}
front: "Kiedy cache ma sens? Trzy warunki"
back: "1) Odczytów jest dużo więcej niż zmian. 2) Te same dane są czytane wielokrotnie. 3) Chwilowa nieaktualność jest akceptowalna albo umiesz niezawodnie unieważniać kopie."
:::
