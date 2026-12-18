---
id: sd02-cache-cdn.l02
title: "Eviction, thundering herd i CDN"
estimated_minutes: 40
objectives:
  - "Odróżniam wygasanie (TTL) od usuwania z braku pamięci (eviction) i porównuję LRU z LFU"
  - "Wiem, jak zbudować LRU o operacjach w czasie O(1)"
  - "Rozpoznaję thundering herd i znam co najmniej trzy sposoby obrony"
  - "Wiem, co robi CDN i jak sterować nim nagłówkiem Cache-Control"
sources:
  - title: "Redis: Key eviction"
    url: "https://redis.io/docs/latest/develop/reference/eviction/"
    kind: docs
  - title: "AWS Builders' Library: Caching challenges and strategies"
    url: "https://aws.amazon.com/builders-library/caching-challenges-and-strategies/"
    kind: article
  - title: "Cloudflare Learning: What is a CDN?"
    url: "https://www.cloudflare.com/learning/cdn/what-is-a-cdn/"
    kind: article
  - title: "MDN: Cache-Control"
    url: "https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control"
    kind: docs
---
## Wygasanie a eviction
To dwa różne mechanizmy i na rozmowie warto ich nie mylić:

- **Wygasanie** (expiration): klucz znika, bo minął jego TTL. Chodzi o **świeżość** danych.
- **Eviction** (usuwanie, wypieranie): cache usuwa klucze, bo **skończyła się pamięć**, nawet jeśli ich TTL
  jeszcze nie minął. Chodzi o **miejsce**.

Cache ma ograniczoną pamięć, więc musi mieć regułę: co wyrzucić, gdy trzeba zrobić miejsce na nowy klucz.
Ta reguła to **polityka eviction**. Dobra polityka wyrzuca to, co najmniej prawdopodobnie będzie znów potrzebne.

W Redisie limit pamięci ustawia `maxmemory`, a regułę `maxmemory-policy`. Domyślna polityka w pliku
konfiguracyjnym Redisa to `noeviction`: po zapełnieniu pamięci Redis niczego nie usuwa, tylko zwraca błąd
przy poleceniach, które dodają dane. Dla cache prawie zawsze ustawia się inną politykę.

:::quiz_single{id=noeviction}
question: "Redis służy jako cache, ma ustawiony limit pamięci i politykę `noeviction`. Pamięć się zapełniła. Co się dzieje przy próbie zapisania nowego klucza?"
options:
  - {text: "Redis zwraca błąd, bo nie usuwa żadnych kluczy, żeby zrobić miejsce", correct: true}
  - {text: "Redis usuwa najdawniej używany klucz", correct: false, why: "Tak działa polityka `allkeys-lru`. `noeviction` niczego nie usuwa."}
  - {text: "Redis usuwa losowy klucz", correct: false, why: "Tak działa `allkeys-random`."}
explanation: "`noeviction` ma sens, gdy Redis jest bazą danych i nie wolno niczego zgubić. Dla cache wybiera się zwykle `allkeys-lru` albo `allkeys-lfu`."
:::

## LRU i LFU
Dwie najważniejsze polityki:

- **LRU** (least recently used): wyrzuć klucz, którego **najdłużej nikt nie użył**. Założenie: to, co było
  potrzebne niedawno, będzie potrzebne znowu.
- **LFU** (least frequently used): wyrzuć klucz używany **najrzadziej**. Założenie: popularne klucze
  pozostaną popularne.

Kiedy się różnią: nocne zadanie przegląda raz wszystkie produkty. W LRU te jednorazowe odczyty wypchną
z cache naprawdę popularne klucze, bo „były używane ostatnio”. LFU je zachowa, bo mają wysoki licznik użyć.
Z kolei LFU wolniej reaguje na zmianę popularności: klucz, który był gorący wczoraj, długo trzyma wysoki licznik.
Redis rozwiązuje to, zmniejszając liczniki z upływem czasu.

Polityki w Redisie mają dwa przedrostki:
- `allkeys-...` wybiera spośród wszystkich kluczy (np. `allkeys-lru`, `allkeys-lfu`).
- `volatile-...` wybiera tylko spośród kluczy, które mają ustawiony TTL (np. `volatile-lru`, `volatile-ttl`).
  Jeśli żaden klucz nie ma TTL, te polityki zachowują się jak `noeviction`.

Szczegół, który warto znać: Redis nie prowadzi dokładnego LRU. Losuje małą próbkę kluczy (domyślnie 5)
i usuwa z niej klucz najdawniej używany. To przybliżenie oszczędza pamięć i w praktyce działa bardzo podobnie.

:::quiz_single{id=lru-lfu}
question: "Sklep ma 1000 bardzo popularnych produktów czytanych cały czas. Raz na dobę zadanie wsadowe czyta po jednym razie wszystkie 5 milionów produktów. Po każdym takim przebiegu hit ratio na godzinę spada. Która polityka lepiej to zniesie?"
options:
  - {text: "LFU, bo jednorazowe odczyty mają niski licznik użyć i nie wypchną popularnych kluczy", correct: true}
  - {text: "LRU, bo zadanie wsadowe czyta dane najświeżej", correct: false, why: "Właśnie to jest problemem: w LRU świeżo przeczytane, ale niepopularne klucze wypierają popularne."}
  - {text: "`noeviction`, bo wtedy nic nie zostanie usunięte", correct: false, why: "Po zapełnieniu pamięci nowe zapisy do cache kończyłyby się błędem."}
explanation: "LRU patrzy na to, kiedy klucz był użyty ostatnio, a LFU na to, jak często. Jednorazowy przegląd wszystkich danych psuje LRU."
:::

## Jak zbudować LRU w O(1)
To częste zadanie na rozmowach (LeetCode „LRU Cache”). Potrzebujesz dwóch operacji w czasie O(1): znajdź klucz
oraz przesuń go na pozycję „ostatnio użyty” albo usuń najdawniej użyty.

Rozwiązanie to dwie struktury naraz:
- **hash mapa**: klucz → węzeł listy (szybkie wyszukiwanie),
- **lista dwukierunkowa**: węzły w kolejności użycia (szybkie przenoszenie i usuwanie z końca).

W Pythonie obie rzeczy łączy `collections.OrderedDict`: `move_to_end(klucz)` przenosi klucz na koniec,
a `popitem(last=False)` usuwa pierwszy, czyli najdawniej używany.

```python
from collections import OrderedDict

class LRU:
    def __init__(self, pojemnosc):
        self.pojemnosc = pojemnosc
        self.dane = OrderedDict()

    def get(self, klucz):
        if klucz not in self.dane:
            return None
        self.dane.move_to_end(klucz)
        return self.dane[klucz]

    def put(self, klucz, wartosc):
        self.dane[klucz] = wartosc
        self.dane.move_to_end(klucz)
        if len(self.dane) > self.pojemnosc:
            self.dane.popitem(last=False)
```

:::code_output{id=lru-kod}
question: "Cache LRU o pojemności 2 (logika jak w klasie wyżej). Co wypisze kod?"
code: |
  from collections import OrderedDict
  d = OrderedDict()
  def put(k, v):
      d[k] = v
      d.move_to_end(k)
      if len(d) > 2:
          d.popitem(last=False)
  put("a", 1)
  put("b", 2)
  d.move_to_end("a")   # odczyt klucza a
  put("c", 3)
  print(list(d))
answer: "['a', 'c']"
distractors: ["['b', 'c']", "['a', 'b']", "['a', 'b', 'c']"]
why: "Po odczycie `a` najdawniej używanym kluczem jest `b`, więc to on wypada przy wstawieniu `c`. Gdyby nie było odczytu, wypadłoby `a`."
:::

## Thundering herd
**Thundering herd** (pędzące stado), nazywany też cache stampede, to sytuacja, w której wiele zapytań naraz
nie znajduje tego samego klucza w cache i wszystkie idą po niego do bazy.

Typowe przyczyny:
- Wygasł TTL bardzo popularnego klucza. W ciągu kilkudziesięciu milisekund tysiąc zapytań trafia na brak
  i każde osobno liczy to samo kosztowne zapytanie.
- **Zimny start**: nowy serwer z pustym cache albo wyczyszczenie całego cache po wdrożeniu.
- Wiele kluczy zapisanych w tej samej chwili z tym samym TTL wygasa jednocześnie.

Skutek bywa samonapędzający: baza zwalnia pod naporem, zapytania przekraczają czas, klienci ponawiają,
a cache dalej jest pusty, bo nikt nie zdążył go wypełnić.

Sposoby obrony:
1. **Łączenie zapytań** (request coalescing): tylko jedno zapytanie na dany klucz idzie do bazy, a reszta czeka
   na jego wynik. W jednym procesie wystarczy blokada na klucz, między serwerami używa się blokady w Redisie.
2. **Losowy rozrzut TTL** (jitter): zamiast dokładnie 300 sekund ustaw od 270 do 330. Klucze przestają wygasać
   w tej samej chwili.
3. **Podawanie starej wartości podczas odświeżania**: jedno zapytanie odświeża klucz w tle, a pozostałe
   dostają jeszcze starą wartość (miękki TTL z poprzedniej lekcji).
4. **Rozgrzewanie cache** (warm-up): wypełnienie cache najważniejszymi kluczami, zanim serwer dostanie ruch.

:::quiz_multi{id=herd-obrona}
question: "Co zmniejsza ryzyko thundering herd po wygaśnięciu popularnego klucza?"
options:
  - {text: "Blokada na klucz: jedno zapytanie liczy wartość, pozostałe czekają na wynik", correct: true}
  - {text: "Losowy rozrzut TTL między kluczami", correct: true}
  - {text: "Podawanie starej wartości, gdy jedno zapytanie odświeża ją w tle", correct: true}
  - {text: "Ustawienie identycznego TTL dla wszystkich kluczy, żeby wygasały razem", correct: false, why: "To przepis na stado: wszystkie klucze znikają w tej samej chwili i cały ruch trafia do bazy."}
  - {text: "Natychmiastowe ponawianie zapytań, które przekroczyły czas", correct: false, why: "Ponowienia dokładają ruchu do bazy, która już nie nadąża."}
:::

:::quiz_single{id=zimny-start}
question: "Po wdrożeniu nowej wersji wyczyszczono cały Redis. Przez kilka minut baza jest przeciążona, a serwis zwraca błędy. Co było przyczyną?"
options:
  - {text: "Zimny start: przy pustym cache każdy odczyt trafia do bazy, która nie była zaplanowana na cały ruch", correct: true}
  - {text: "Nowa wersja kodu ma wolniejsze zapytania SQL", correct: false, why: "To możliwe, ale opis wskazuje na coś prostszego: problem pojawia się zaraz po wyczyszczeniu cache i mija, gdy cache się zapełni."}
  - {text: "Redis po wyczyszczeniu działa wolniej", correct: false, why: "Pusty Redis odpowiada szybko. Kłopot w tym, że odpowiada „nie mam”."}
explanation: "Czyszczenie całego cache naraz to prosta droga do awarii. Bezpieczniej zmieniać wersję kluczy stopniowo albo rozgrzać cache przed przełączeniem ruchu."
:::

## CDN
**CDN** (content delivery network) to rozproszona geograficznie grupa serwerów, które trzymają kopie treści
blisko użytkowników. Serwer CDN, do którego trafia użytkownik, nazywa się serwerem brzegowym (edge),
a Twój serwer z oryginałem treści to **origin**.

Jak to działa: użytkownik z Warszawy prosi o plik. Zapytanie trafia do pobliskiego serwera brzegowego.
Jeśli ma on kopię, odpowiada od razu. Jeśli nie, pobiera plik z origin, zapisuje u siebie i odpowiada.
Kolejni użytkownicy z okolicy dostają już kopię.

Co to daje (lista ze strony Cloudflare):
- krótszy czas ładowania, bo treść leży bliżej (pamiętaj: pakiet między kontynentami to rząd 150 ms),
- mniejszy ruch i koszt transferu po stronie origin,
- większa dostępność dzięki wielu serwerom,
- ochrona przed częścią ataków, np. DDoS.

CDN nie zastępuje hostingu: nie jest miejscem, gdzie treść „mieszka”, tylko warstwą kopii przed origin.

Najlepiej nadają się do niego treści identyczne dla wszystkich: obrazy, wideo, pliki CSS i JavaScript.
Odpowiedzi API zależne od użytkownika wymagają dużej ostrożności, bo błąd w konfiguracji może sprawić,
że jeden użytkownik zobaczy dane innego.

## Cache-Control
O tym, co wolno zapisać w cache przeglądarki i CDN, decyduje nagłówek odpowiedzi `Cache-Control`.
Najważniejsze dyrektywy (opisy według MDN):

| Dyrektywa | Znaczenie |
|---|---|
| `max-age=N` | odpowiedź jest świeża przez N sekund od wygenerowania |
| `s-maxage=N` | to samo, ale tylko dla cache współdzielonych (np. CDN); ma pierwszeństwo przed `max-age` |
| `private` | wolno zapisać tylko w cache prywatnym (przeglądarka), nie w CDN |
| `public` | wolno zapisać w cache współdzielonym |
| `no-cache` | wolno zapisać, ale przed każdym użyciem trzeba potwierdzić aktualność u origin |
| `no-store` | nie wolno zapisywać w żadnym cache |
| `immutable` | odpowiedź nie zmieni się, dopóki jest świeża |

Najczęstsza pomyłka: `no-cache` **nie znaczy** „nie zapisuj”. Do tego służy `no-store`.

Jak unieważnia się pliki w CDN:
- **Wersja w nazwie pliku**: `app.3f9a1c.js` zamiast `app.js`. Nowa wersja to nowy adres, więc stary plik
  można trzymać w cache bardzo długo (`max-age=31536000, immutable`). To metoda zalecana dla plików statycznych.
- **Purge**: polecenie dla CDN, żeby usunął kopie danego adresu. Przydatne awaryjnie, ale wolniejsze i nie
  czyści cache w przeglądarkach użytkowników.

:::quiz_single{id=no-cache}
question: "Odpowiedź z danymi konta bankowego nie może zostać zapisana w żadnym cache. Który nagłówek jest właściwy?"
options:
  - {text: "`Cache-Control: no-store`", correct: true}
  - {text: "`Cache-Control: no-cache`", correct: false, why: "`no-cache` pozwala zapisać odpowiedź, wymaga tylko potwierdzenia aktualności przed każdym użyciem."}
  - {text: "`Cache-Control: private, max-age=3600`", correct: false, why: "To pozwala przeglądarce trzymać odpowiedź przez godzinę. Chroni tylko przed cache współdzielonym."}
  - {text: "`Cache-Control: s-maxage=0`", correct: false, why: "`s-maxage` dotyczy tylko cache współdzielonych. Przeglądarka nadal mogłaby zapisać odpowiedź."}
:::

## Sprawdź się

:::match{id=wygasanie-eviction}
question: "Dopasuj pojęcie do opisu."
pairs:
  - {left: "Wygasanie (TTL)", right: "klucz znika, bo minął ustalony czas życia"}
  - {left: "Eviction", right: "klucz znika, bo zabrakło pamięci"}
  - {left: "LRU", right: "usuwany jest klucz najdawniej używany"}
  - {left: "LFU", right: "usuwany jest klucz używany najrzadziej"}
explanation: "Wygasanie dba o świeżość, eviction o miejsce. LRU i LFU to polityki eviction: pierwsza patrzy na czas ostatniego użycia, druga na częstość użyć."
:::

:::quiz_single{id=lru-struktury}
question: "Jakie struktury danych dają cache LRU z operacjami odczytu i zapisu w czasie O(1)?"
options:
  - {text: "Hash mapa i lista dwukierunkowa", correct: true}
  - {text: "Sama hash mapa z czasem ostatniego użycia w wartości", correct: false, why: "Znalezienie najdawniej używanego klucza wymagałoby przejrzenia całej mapy, czyli O(n)."}
  - {text: "Kopiec (heap) z czasem ostatniego użycia", correct: false, why: "Aktualizacja pozycji przy każdym odczycie kosztuje O(log n), a nie O(1)."}
explanation: "Mapa znajduje węzeł w O(1), a lista dwukierunkowa pozwala go przenieść na koniec albo usunąć z początku w O(1)."
:::

:::true_false{id=volatile}
statement: "Przy polityce `volatile-lru` Redis może usunąć dowolny klucz, także taki, który nie ma ustawionego TTL."
answer: false
why: "Polityki `volatile-...` wybierają tylko spośród kluczy z ustawionym TTL. Jeśli takich nie ma, zachowują się jak `noeviction`."
:::

:::quiz_single{id=wersja-pliku}
question: "Wdrażasz nową wersję pliku JavaScript, a użytkownicy przez wiele godzin dostają starą z CDN i z cache przeglądarki. Jakie rozwiązanie jest docelowe?"
options:
  - {text: "Skrót treści w nazwie pliku, np. `app.3f9a1c.js`, i długi czas życia w cache", correct: true}
  - {text: "Ustawienie `no-store` dla wszystkich plików statycznych", correct: false, why: "Zadziała, ale wyłączy cache i CDN straci sens: każdy użytkownik za każdym razem pobierze plik od nowa."}
  - {text: "Ręczny purge w CDN po każdym wdrożeniu", correct: false, why: "Purge nie czyści cache w przeglądarkach, więc część użytkowników nadal zobaczy stary plik."}
explanation: "Nowa treść dostaje nowy adres, więc problem unieważniania znika. Stare adresy po prostu przestają być używane."
:::

:::cloze{id=cdn-cloze}
text: "Serwer z oryginałem treści, z którego CDN pobiera pliki, nazywa się {{c1::origin}}. Dyrektywa Cache-Control zabraniająca zapisu w jakimkolwiek cache to {{c2::no-store}}."
accept: {c1: ["origin server", "serwer origin", "serwer źródłowy"], c2: ["no store", "nostore"]}
explanation: "CDN to warstwa kopii przed origin. Uwaga na pułapkę: `no-cache` pozwala zapisać odpowiedź (z obowiązkiem rewalidacji), a zakaz zapisu daje dopiero `no-store`."
:::

:::flashcard{id=herd}
front: "Thundering herd: co to i jak się bronić?"
back: "Wiele zapytań naraz trafia na brak tego samego klucza (wygasły gorący klucz, zimny start) i wszystkie idą do bazy. Obrona: jedno zapytanie liczy, reszta czeka (request coalescing); losowy rozrzut TTL; podawanie starej wartości podczas odświeżania; rozgrzanie cache przed ruchem."
:::
