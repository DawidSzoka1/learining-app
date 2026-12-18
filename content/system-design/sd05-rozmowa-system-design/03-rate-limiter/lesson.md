---
id: sd05-rozmowa-system-design.l03
title: "Przykład 2: rate limiter krok po kroku"
estimated_minutes: 45
objectives:
  - "Przechodzę przez plan rozmowy na przykładzie rozproszonego rate limitera"
  - "Porównuję algorytmy: stałe okno, dziennik zapytań, przesuwane okno z licznikami, token bucket"
  - "Wyjaśniam, dlaczego stan limitera musi być wspólny i dlaczego aktualizacja musi być atomowa"
  - "Uzasadniam wybór między fail open i fail closed oraz wiem, co zwrócić klientowi"
sources:
  - title: "Stripe: Scaling your API with rate limiters"
    url: "https://stripe.com/blog/rate-limiters"
    kind: article
  - title: "Cloudflare: How we built rate limiting capable of scaling to millions of domains"
    url: "https://blog.cloudflare.com/counting-things-a-lot-of-different-things/"
    kind: article
  - title: "RFC 6585: Additional HTTP Status Codes (429 Too Many Requests)"
    url: "https://www.rfc-editor.org/rfc/rfc6585.html"
    kind: docs
  - title: "Hello Interview: Design a Distributed Rate Limiter"
    url: "https://www.hellointerview.com/learn/system-design/problem-breakdowns/distributed-rate-limiter"
    kind: article
---
## Krok 1: wymagania
Polecenie: „Zaprojektuj rate limiter dla publicznego API”. **Rate limiter** ogranicza liczbę zapytań,
jakie jeden klient może wykonać w jednostce czasu.

Po co: jeden klient (błąd w pętli, zbyt gorliwy skrypt, atak) nie może zabrać zasobów wszystkim pozostałym.
To element ochrony przed przeciążeniem i sposób na sprawiedliwy podział zasobów.

**Funkcjonalne:**
1. Dla każdego zapytania zdecyduj: przepuścić czy odrzucić, na podstawie tożsamości klienta
   (klucz API, identyfikator użytkownika albo adres IP).
2. Reguły są konfigurowalne, np. „100 zapytań na minutę na użytkownika”.
3. Odrzucone zapytanie dostaje czytelną odpowiedź z informacją, kiedy spróbować ponownie.

**Niefunkcjonalne:**
- **Mały narzut:** sprawdzenie odbywa się przy każdym zapytaniu, więc ma kosztować pojedyncze milisekundy.
- **Wysoka dostępność:** awaria limitera nie powinna wyłączyć całego API.
- **Dokładność w rozsądnych granicach:** limit 100 nie musi być egzekwowany co do jednego zapytania, ale
  nie może przepuszczać dwukrotności.
- **Skala:** wiele serwerów obsługuje ruch równocześnie, a limit ma być wspólny.

Pytanie do rekrutera, które warto zadać: co jest gorsze, przepuścić trochę za dużo, czy odrzucić kogoś
niesłusznie? Odpowiedź wpłynie na wybór algorytmu i zachowanie przy awarii.

## Krok 2: gdzie stoi limiter
Trzy możliwości (podział za opracowaniem Hello Interview):

- **W pamięci każdego serwera aplikacji.** Najprostsze i najszybsze, ale każdy serwer liczy osobno.
  Przy 10 serwerach i limicie 100 klient może wykonać nawet 1000 zapytań, bo każdy serwer widzi tylko
  swoją część.
- **Osobna usługa**, którą serwery pytają o zgodę. Jeden wspólny stan, ale dodatkowe zapytanie sieciowe
  i kolejny element, który może paść.
- **W bramie API albo load balancerze**, przed serwerami aplikacji. Nadmiarowy ruch jest odrzucany na brzegu,
  zanim zużyje zasoby aplikacji. Brama widzi tylko dane z zapytania (nagłówki, IP, token) i potrzebuje
  wspólnego magazynu stanu.

Typowy wybór: limiter w bramie API, a liczniki w szybkim magazynie wspólnym dla wszystkich instancji,
najczęściej w Redisie. Tak robi m.in. Stripe.

:::quiz_single{id=lokalny-limiter}
question: "API działa na 8 serwerach za load balancerem z round robin. Każdy serwer liczy zapytania klienta we własnej pamięci, a limit to 100 na minutę. Ile zapytań na minutę może w praktyce wykonać jeden klient?"
options:
  - {text: "Około 800, bo każdy serwer osobno pozwala na 100", correct: true}
  - {text: "Dokładnie 100, bo limit jest ustawiony na 100", correct: false, why: "Limit jest sprawdzany osobno na każdym serwerze, a żaden nie widzi zapytań obsłużonych przez pozostałe."}
  - {text: "Około 12, bo limit dzieli się na 8 serwerów", correct: false, why: "Nikt go nie dzieli: każdy serwer ma skonfigurowane pełne 100."}
explanation: "Limit ma sens tylko wtedy, gdy wszystkie serwery widzą ten sam licznik. Stąd wspólny magazyn stanu."
:::

## Algorytm 1: stałe okno
**Stałe okno** (fixed window): czas dzieli się na równe odcinki, np. minuty. Dla każdego klienta i każdego
okna jest jeden licznik. Zapytanie zwiększa licznik; jeśli licznik przekracza limit, zapytanie jest odrzucane.
Na początku nowego okna licznik startuje od zera.

Zalety: jeden licznik na klienta, banalna implementacja.

Wada: **skok na granicy okien**. Limit to 100 na minutę. Klient wysyła 100 zapytań w ostatniej sekundzie
jednej minuty i 100 w pierwszej sekundzie następnej. Oba okna są w porządku, a system dostał 200 zapytań
w dwie sekundy.

:::quiz_single{id=granica}
question: "Limit: 100 zapytań na minutę, algorytm stałego okna. Ile najwięcej zapytań klient może wykonać w ciągu dowolnych 60 sekund?"
options:
  - {text: "Prawie 200: 100 pod koniec jednego okna i 100 na początku następnego", correct: true}
  - {text: "Dokładnie 100", correct: false, why: "100 to limit na okno wyrównane do pełnej minuty. Odcinek 60 sekund, który obejmuje granicę dwóch okien, może zawierać zapytania z obu."}
  - {text: "Bez ograniczeń", correct: false, why: "Każde okno nadal ma limit 100, więc dowolne 60 sekund obejmuje najwyżej dwa okna, czyli do 200 zapytań."}
explanation: "To główny powód, dla którego stałe okno bywa niewystarczające, mimo że jest najprostsze."
:::

## Algorytmy 2 i 3: przesuwane okno
**Dziennik zapytań** (sliding window log): dla każdego klienta przechowujesz czasy wszystkich jego zapytań
z ostatniej minuty. Przy nowym zapytaniu usuwasz starsze niż minuta i liczysz resztę.
- Zaleta: dokładny.
- Wada: pamięć i czas rosną z liczbą zapytań. Przy dużych limitach i wielu klientach to drogie.

**Przesuwane okno z licznikami** (sliding window counter): przybliżenie, które potrzebuje tylko dwóch liczb
na klienta: licznika poprzedniego okna i licznika bieżącego. Szacunek liczby zapytań w ostatniej minucie:

```
szacunek = poprzednie × (część poprzedniego okna, która nadal
                         mieści się w ostatniej minucie) + bieżące
```

Przykład z bloga Cloudflare: limit 50 na minutę, w poprzedniej minucie były 42 zapytania, bieżąca minuta
trwa od 15 sekund i ma 18 zapytań. Z poprzedniego okna „liczy się” jeszcze 45 z 60 sekund, czyli 75%.
Szacunek: 42 × 0,75 + 18 = 49,5. Jeszcze się mieści, ale kolejne zapytanie w tej sekundzie przekroczy limit.

Przybliżenie zakłada, że zapytania w poprzednim oknie były rozłożone równo. Cloudflare podaje, że
w ich teście na 400 mln zapytań błędnie potraktowane (przepuszczone lub ograniczone) zostało 0,003% zapytań.

:::code_output{id=sliding}
question: "Limit to 50 na minutę. Co wypisze kod liczący szacunek dla przesuwanego okna z licznikami?"
code: |
  poprzednie, biezace = 42, 18
  minelo = 15            # sekund bieżącego okna
  waga = (60 - minelo) / 60
  print(poprzednie * waga + biezace)
answer: "49.5"
distractors: ["60.0", "28.5", "18"]
why: "Poprzednie okno liczy się w 75% (45 z 60 sekund): 42 × 0,75 = 31,5. Plus 18 z bieżącego daje 49,5, czyli tuż poniżej limitu 50."
:::

## Algorytm 4: token bucket
**Token bucket** (kubełek żetonów): każdy klient ma kubełek o ustalonej **pojemności**. Żetony przybywają
w stałym **tempie**, aż do zapełnienia kubełka. Każde zapytanie zabiera jeden żeton. Pusty kubełek oznacza
odmowę.

Dwa parametry mają jasne znaczenie:
- **tempo** to dozwolona średnia częstość zapytań,
- **pojemność** to dozwolony chwilowy zryw (burst).

Przykład: tempo 10 na sekundę, pojemność 50. Klient, który długo milczał, może wysłać 50 zapytań naraz,
a potem najwyżej 10 na sekundę.

Implementacja nie wymaga dosypywania żetonów w tle. Wystarczy pamiętać dwie liczby na klienta: liczbę żetonów
i czas ostatniej aktualizacji. Przy każdym zapytaniu doliczasz `(teraz − ostatnio) × tempo`, przycinasz
do pojemności i sprawdzasz, czy jest co najmniej jeden żeton.

Zalety: mało pamięci, O(1) na zapytanie, naturalna obsługa zrywów. Stripe opisuje ten algorytm jako podstawę
swojego limitera. Wada: trzeba dobrać dwa parametry.

Spotkasz też nazwę **leaky bucket** (cieknący kubełek): zapytania wpadają do kubełka i „wyciekają”
w stałym tempie, co wygładza ruch wychodzący.

:::match{id=algorytmy}
question: "Dopasuj algorytm do jego cechy."
explanation: "Na rozmowie przedstaw co najmniej dwa algorytmy i wybierz jeden z uzasadnieniem; częsty wybór to token bucket albo przesuwane okno z licznikami."
pairs:
  - {left: "Stałe okno", right: "jeden licznik, ale możliwa podwójna liczba zapytań na granicy okien"}
  - {left: "Dziennik zapytań", right: "dokładny, ale pamięta czas każdego zapytania"}
  - {left: "Przesuwane okno z licznikami", right: "dwa liczniki i ważona suma jako przybliżenie"}
  - {left: "Token bucket", right: "stałe tempo uzupełniania i pojemność określająca dozwolony zryw"}
:::

:::quiz_single{id=bucket-parametry}
question: "Token bucket ma pojemność 20 i tempo 5 żetonów na sekundę. Klient nie wysyłał nic przez minutę, po czym wysyła 30 zapytań w jednej chwili. Ile zostanie przepuszczonych?"
options:
  - {text: "20, bo kubełek nie mieści więcej żetonów niż pojemność", correct: true}
  - {text: "30, bo przez minutę przybyło 300 żetonów", correct: false, why: "Żetony ponad pojemność przepadają. Po minucie kubełek ma 20, a nie 300."}
  - {text: "5, bo tempo to 5 na sekundę", correct: false, why: "Tempo ogranicza średnią. Zryw jest ograniczony pojemnością, czyli 20."}
:::

## Zadanie: token bucket w kodzie
Zaimplementuj limiter dla wielu klientów. Czas jest przekazywany jako argument, więc rozwiązanie da się
testować bez czekania.

:::task{ref=tasks/t1-kubelek-zetonow}
:::

## Wspólny stan i atomowość
Wszystkie instancje limitera muszą widzieć ten sam stan, więc trzymasz go w Redisie: klucz to np.
`limit:{klient}`, a wartość to liczba żetonów i czas ostatniej aktualizacji. Klucze dostają TTL, żeby
stan nieaktywnych klientów sam znikał.

Pułapka: sekwencja „odczytaj stan, policz, zapisz” wykonana jako trzy osobne polecenia ma **wyścig**.
Dwie instancje równocześnie odczytują „został 1 żeton”, obie uznają, że wolno, i obie zapisują 0.
Przeszły dwa zapytania zamiast jednego.

Rozwiązanie: cała sekwencja musi być **atomowa**. W Redisie robi się to skryptem Lua, który serwer wykonuje
w całości bez przeplatania z innymi poleceniami, albo pojedynczym atomowym poleceniem, np. `INCR`
dla liczników okien.

Skalowanie samego Redisa: stan każdego klienta jest niezależny, więc dane dzieli się na shardy według
identyfikatora klienta. Każde sprawdzenie dotyczy jednego klucza, czyli jednego sharda.

:::quiz_single{id=wyscig-limiter}
question: "Limiter wykonuje w Redisie trzy osobne polecenia: odczyt liczby żetonów, obliczenie w aplikacji, zapis nowej liczby. Pod dużym ruchem klienci przekraczają limit. Dlaczego?"
options:
  - {text: "Dwa równoległe zapytania odczytują ten sam stan, zanim którekolwiek zapisze zmianę, i oba zostają przepuszczone", correct: true}
  - {text: "Redis gubi zapisy pod dużym ruchem", correct: false, why: "Zapisy docierają. Problemem jest to, że decyzja zapada na podstawie stanu, który w międzyczasie zmienił ktoś inny."}
  - {text: "Token bucket nie nadaje się do systemów rozproszonych", correct: false, why: "Nadaje się, pod warunkiem że odczyt, obliczenie i zapis są jedną atomową operacją."}
explanation: "To klasyczny wyścig typu „sprawdź, potem zmień”. Naprawia go atomowe wykonanie całości, np. skrypt Lua w Redisie."
:::

## Odpowiedź dla klienta i awaria limitera
**Odpowiedź przy odrzuceniu:** kod **429 Too Many Requests**. RFC 6585 definiuje go jako informację, że
użytkownik wysłał zbyt wiele zapytań w danym czasie, i pozwala dołączyć nagłówek `Retry-After` z informacją,
ile czekać. Ten sam dokument zaznacza, że nie określa, jak serwer rozpoznaje użytkownika ani jak liczy
zapytania: to decyzja projektanta. W praktyce dodaje się też nagłówki informujące o limicie i pozostałej
liczbie zapytań (często `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`), żeby poprawnie
napisany klient mógł zwolnić sam.

**Gdy Redis jest niedostępny**, limiter nie może sprawdzić stanu. Dwie możliwości:
- **Fail open**: przepuszczaj wszystko. API działa dalej, ale chwilowo bez ochrony.
- **Fail closed**: odrzucaj wszystko. Backend jest chroniony, ale API jest niedostępne dla użytkowników.

Nie ma jednej dobrej odpowiedzi i źródła różnią się wyborem. Stripe opisuje podejście fail open: błędy
limitera, także awaria Redisa, nie powinny psuć działającego API. Opracowanie Hello Interview dla swojego
przypadku wybiera fail closed, uzasadniając to tak, że krótki okres odrzuconych zapytań jest lepszy niż
kaskadowa awaria całej platformy. Na rozmowie nazwij oba warianty i wybierz jeden **z uzasadnieniem
wynikającym z wymagań**. Możliwy kompromis to awaryjny, zgrubny limit w pamięci każdej instancji.

Praktyczna rada Stripe'a dotycząca wdrożenia: najpierw uruchom limiter w trybie obserwacji (dark launch),
w którym tylko zapisuje, co by odrzucił, dobierz progi na prawdziwym ruchu i miej wyłącznik awaryjny.

:::quiz_single{id=fail-open}
question: "Redis z licznikami limitera przestaje odpowiadać. Limiter chroni publiczne API sklepu, a backend ma duży zapas mocy. Która decyzja i uzasadnienie są spójne?"
options:
  - {text: "Fail open: przepuszczać ruch, bo niedostępność API kosztuje więcej niż chwilowy brak limitów przy zapasie mocy", correct: true}
  - {text: "Fail closed: odrzucać wszystko, bo wtedy nikt nie przekroczy limitu", correct: false, why: "To wyłącza sklep z powodu awarii elementu pomocniczego, mimo że backend poradziłby sobie z ruchem. Fail closed ma sens, gdy brak ochrony grozi przeciążeniem i awarią całości."}
  - {text: "Nie da się nic zrobić, API musi zwracać błąd 500", correct: false, why: "Zachowanie przy awarii zależności trzeba zaprojektować. Błąd 500 to brak decyzji."}
explanation: "Wybór zależy od tego, co jest groźniejsze: chwilowy brak limitów czy niedostępność. Przy małym zapasie mocy i ryzyku przeciążenia odpowiedź mogłaby być odwrotna."
:::

## Sprawdź się

:::quiz_single{id=kod-429}
question: "Jaki kod HTTP zwraca się klientowi, który przekroczył limit zapytań, i jaki nagłówek mówi mu, kiedy spróbować ponownie?"
options:
  - {text: "429 Too Many Requests i `Retry-After`", correct: true}
  - {text: "403 Forbidden i `Location`", correct: false, why: "403 oznacza brak uprawnień, a `Location` służy do przekierowań."}
  - {text: "500 Internal Server Error i `Retry-After`", correct: false, why: "500 oznacza błąd po stronie serwera. Tu serwer działa poprawnie i celowo odmawia."}
  - {text: "404 Not Found i `Cache-Control`", correct: false, why: "404 oznacza brak zasobu, a `Cache-Control` steruje pamięcią podręczną."}
:::

:::true_false{id=dziennik}
statement: "Dziennik zapytań (sliding window log) zużywa tyle samo pamięci na klienta co token bucket."
answer: false
why: "Dziennik pamięta czas każdego zapytania z okna, więc pamięć rośnie z limitem. Token bucket pamięta dwie liczby na klienta niezależnie od limitu."
:::

:::quiz_multi{id=gdzie-limiter}
question: "Co przemawia za umieszczeniem limitera w bramie API zamiast w kodzie każdej usługi?"
options:
  - {text: "Nadmiarowy ruch jest odrzucany, zanim zużyje zasoby serwerów aplikacji", correct: true}
  - {text: "Reguły są w jednym miejscu, a nie powielone w każdej usłudze", correct: true}
  - {text: "Brama nie potrzebuje wspólnego magazynu stanu", correct: false, why: "Bram jest zwykle kilka, więc one też muszą dzielić liczniki, np. w Redisie."}
  - {text: "Brama zna pełny kontekst biznesowy każdego zapytania", correct: false, why: "Brama widzi tylko to, co jest w zapytaniu: nagłówki, adres IP, token. To jej ograniczenie."}
:::

:::cloze{id=bucket-cloze}
text: "W algorytmie token bucket parametr {{c1::tempo}} określa średnią dozwoloną częstość zapytań, a {{c2::pojemność}} określa największy dozwolony zryw."
accept: {c1: ["tempo uzupełniania", "rate", "szybkość uzupełniania"], c2: ["pojemnosc", "pojemność kubełka", "capacity", "rozmiar kubełka"]}
explanation: "Żetony przybywają w stałym tempie, ale kubełek nie przyjmie ich więcej, niż wynosi pojemność."
:::

:::flashcard{id=limiter-podsumowanie}
front: "Rate limiter w pięciu decyzjach"
back: "1) Kogo liczysz: klucz API, użytkownik lub IP. 2) Gdzie: zwykle brama API. 3) Algorytm: np. token bucket (tempo i pojemność) albo przesuwane okno z licznikami. 4) Stan: wspólny magazyn (Redis), aktualizacja atomowa. 5) Zachowanie: odpowiedź 429 z Retry-After oraz świadomy wybór fail open albo fail closed przy awarii."
:::
