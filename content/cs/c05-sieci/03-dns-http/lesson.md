---
id: c05-sieci.l03
title: "DNS i HTTP: od nazwy do odpowiedzi"
estimated_minutes: 45
objectives:
  - "Opisuję drogę zapytania DNS od resolvera do serwera autorytatywnego"
  - "Znam rekordy A, AAAA, CNAME, MX, TXT, NS i rozumiem TTL"
  - "Czytam żądanie i odpowiedź HTTP oraz rozróżniam klasy kodów statusu"
  - "Wyjaśniam, co zmieniły HTTP/2 i HTTP/3 względem HTTP/1.1"
sources:
  - title: "RFC 1034: Domain Names, Concepts and Facilities"
    url: "https://www.rfc-editor.org/rfc/rfc1034"
    kind: docs
  - title: "RFC 9110: HTTP Semantics"
    url: "https://www.rfc-editor.org/rfc/rfc9110"
    kind: docs
  - title: "RFC 9113: HTTP/2"
    url: "https://www.rfc-editor.org/rfc/rfc9113"
    kind: docs
  - title: "RFC 9114: HTTP/3"
    url: "https://www.rfc-editor.org/rfc/rfc9114"
    kind: docs
  - title: "curl: strona podręcznika"
    url: "https://curl.se/docs/manpage.html"
    kind: docs
---
## DNS: książka telefoniczna internetu
Ludzie pamiętają nazwy (`example.com`), a pakiety IP potrzebują adresów. **DNS** (Domain Name System) tłumaczy
jedno na drugie. To rozproszona, hierarchiczna baza: nikt nie trzyma całości, każdy poziom wie tylko, kogo zapytać dalej.

Nazwę czyta się od prawej: `www.example.com.` to korzeń (kropka na końcu), domena najwyższego poziomu
(**TLD**) `com`, domena `example` i host `www`.

Gdy program pyta o `www.example.com`, dzieje się to:

1. System sprawdza lokalnie: plik `/etc/hosts` i własną pamięć podręczną.
2. Pyta **resolver rekurencyjny** z konfiguracji (`/etc/resolv.conf`). To serwer operatora, firmy albo publiczny,
   np. `1.1.1.1` lub `8.8.8.8`. Jeśli resolver ma odpowiedź w pamięci podręcznej, od razu ją zwraca.
3. Jeśli nie ma, resolver pyta **serwer główny (root)**: „kto obsługuje `com`?”.
4. Potem pyta serwer **TLD** `com`: „kto obsługuje `example.com`?”.
5. Na końcu pyta **serwer autorytatywny** domeny `example.com`, który zna odpowiedź: rekord z adresem IP.
6. Resolver zapamiętuje odpowiedź na czas **TTL** i odsyła ją klientowi.

Twój komputer wysyła więc jedno pytanie, a całą wędrówkę wykonuje resolver. DNS używa portu **53**: zwykle UDP,
a TCP dla dużych odpowiedzi i transferów stref.

:::order{id=dns-droga}
question: "Ułóż kroki rozwiązywania nazwy `www.example.com`, gdy nikt nie ma jej w pamięci podręcznej."
steps:
  - "System sprawdza /etc/hosts i lokalną pamięć podręczną"
  - "System pyta resolver rekurencyjny z /etc/resolv.conf"
  - "Resolver pyta serwer główny (root) o serwery domeny com"
  - "Resolver pyta serwer TLD com o serwery domeny example.com"
  - "Resolver pyta serwer autorytatywny example.com o rekord dla www"
  - "Resolver zapisuje odpowiedź na czas TTL i zwraca ją klientowi"
explanation: "Klient zadaje jedno pytanie rekurencyjne. Resolver zadaje kolejne pytania w dół hierarchii: root, TLD, serwer autorytatywny."
:::

## Rekordy i TTL
Strefa DNS to zbiór **rekordów**. Każdy ma nazwę, typ, wartość i TTL.

| Typ | Co zawiera | Przykład użycia |
|---|---|---|
| `A` | adres IPv4 | `app.example.com` wskazuje na `203.0.113.10` |
| `AAAA` | adres IPv6 | to samo dla IPv6 |
| `CNAME` | alias: inna **nazwa**, o którą trzeba zapytać dalej | `www` wskazuje na nazwę load balancera |
| `MX` | serwery pocztowe domeny (z priorytetem) | dokąd dostarczać pocztę |
| `TXT` | dowolny tekst | weryfikacja właściciela domeny, SPF, wyzwania Let's Encrypt |
| `NS` | serwery autorytatywne strefy | delegacja domeny |
| `PTR` | nazwa dla adresu IP (odwrotny DNS) | `dig -x` |

**TTL** (time to live) to liczba sekund, przez które resolver może trzymać odpowiedź w pamięci podręcznej.
To kompromis:

- wysoki TTL (np. 86400, czyli doba): mniej zapytań i szybsze odpowiedzi, ale zmiana rekordu dociera do użytkowników nawet po dobie,
- niski TTL (np. 60): zmiany widać szybko (przydatne przy przełączaniu ruchu po awarii), ale resolvery pytają częściej.

Stąd praktyka przed migracją: **najpierw obniż TTL**, odczekaj tyle, ile wynosił stary TTL, i dopiero wtedy
zmień adres. „Propagacja DNS” to nic innego jak wygasanie starych wpisów w pamięciach podręcznych.

Ograniczenie CNAME: nazwa z rekordem CNAME nie może mieć innych rekordów. Wierzchołek strefy (`example.com`)
musi mieć rekordy NS i SOA, więc nie może być aliasem. Dostawcy DNS obchodzą to własnymi typami (ALIAS, ANAME).

:::quiz_single{id=ttl-migracja}
question: "Rekord A domeny ma TTL 86400. O 12:00 zmieniasz go na adres nowego serwera i od razu wyłączasz stary. Co zobaczą użytkownicy?"
options:
  - {text: "Część z nich nawet przez dobę będzie trafiać na stary, wyłączony adres, bo resolvery mają go w pamięci podręcznej", correct: true}
  - {text: "Wszyscy od razu trafią na nowy serwer, bo DNS aktualizuje się natychmiast", correct: false, why: "Serwer autorytatywny odpowiada od razu po nowemu, ale resolvery mają prawo używać starej odpowiedzi do końca TTL."}
  - {text: "Domena przestanie działać u wszystkich na 24 godziny", correct: false, why: "Resolvery, które nie miały wpisu w pamięci podręcznej albo którym już wygasł, dostaną nowy adres."}
explanation: "Poprawna kolejność: obniżyć TTL z wyprzedzeniem, odczekać stary TTL, zmienić rekord, a stary serwer wyłączyć dopiero wtedy, gdy ruch na nim zaniknie."
:::

:::match{id=rekordy}
question: "Dopasuj typ rekordu DNS do zawartości"
pairs:
  - {left: "A", right: "adres IPv4"}
  - {left: "AAAA", right: "adres IPv6"}
  - {left: "CNAME", right: "alias do innej nazwy"}
  - {left: "MX", right: "serwer pocztowy domeny"}
  - {left: "TXT", right: "dowolny tekst, np. weryfikacja domeny"}
explanation: "Rekord A lub AAAA kończy wyszukiwanie adresem. CNAME każe zapytać jeszcze raz, o inną nazwę."
:::

## DNS w praktyce: dig i pliki lokalne
Podstawowe narzędzie to `dig`:

```bash
dig example.com                  # pełna odpowiedź: sekcja ANSWER z TTL i typem
dig +short example.com AAAA      # sam wynik
dig @1.1.1.1 example.com         # zapytaj konkretny resolver
dig +trace example.com           # pokaż drogę: root, TLD, serwer autorytatywny
dig -x 1.1.1.1                   # odwrotny DNS (rekord PTR)
```

W pełnej odpowiedzi patrz na `status:` w nagłówku. `NOERROR` znaczy, że nazwa istnieje, `NXDOMAIN`, że nie
istnieje, a `SERVFAIL`, że resolver nie zdołał uzyskać odpowiedzi.

Pliki po stronie klienta:

- `/etc/hosts`: ręczne wpisy `adres nazwa`. Sprawdzane **przed** DNS (kolejność ustala linia `hosts:` w `/etc/nsswitch.conf`).
- `/etc/resolv.conf`: adresy resolverów (`nameserver ...`). W Ubuntu często jest tam `127.0.0.53`, czyli lokalna
  usługa `systemd-resolved`; prawdziwe serwery pokaże wtedy `resolvectl status`.

Pułapka diagnostyczna: `dig` pyta serwer DNS bezpośrednio i **pomija `/etc/hosts`**. Żeby zobaczyć, co naprawdę
dostanie aplikacja, użyj `getent hosts nazwa`.

:::quiz_single{id=dig-hosts}
question: "Dopisałeś do `/etc/hosts` linię `10.0.0.5 api.test`. `curl http://api.test` łączy się z 10.0.0.5, ale `dig api.test` zwraca NXDOMAIN. Dlaczego?"
options:
  - {text: "dig pyta bezpośrednio serwer DNS i nie czyta /etc/hosts, a curl korzysta z systemowego rozwiązywania nazw", correct: true}
  - {text: "Wpis w /etc/hosts zacznie działać dopiero po restarcie systemu", correct: false, why: "Plik jest czytany przy każdym zapytaniu, co widać po działającym curl."}
  - {text: "dig ma własną pamięć podręczną ze starą odpowiedzią", correct: false, why: "dig nie przechowuje odpowiedzi. Każde wywołanie wysyła nowe zapytanie do serwera DNS."}
explanation: "Do sprawdzenia tego, co widzi aplikacja, służy `getent hosts api.test`. dig pokazuje, co odpowiada DNS."
:::

## HTTP: żądanie i odpowiedź
**HTTP** to protokół warstwy aplikacji typu pytanie i odpowiedź. Klient wysyła **żądanie**, serwer odsyła
**odpowiedź**. W wersji 1.1 to zwykły tekst:

```http
GET /api/users?page=2 HTTP/1.1
Host: example.com
Accept: application/json

```

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 24

{"users": [], "page": 2}
```

Żądanie to: **metoda**, ścieżka, wersja, potem **nagłówki**, pusta linia i opcjonalne ciało. Nagłówek `Host`
jest obowiązkowy: dzięki niemu jeden serwer pod jednym adresem IP obsługuje wiele domen.

Metody i ich własności:

| Metoda | Do czego | Bezpieczna (nie zmienia stanu) | Idempotentna (powtórzenie daje ten sam skutek) |
|---|---|---|---|
| GET | pobierz | tak | tak |
| POST | utwórz lub wykonaj akcję | nie | **nie** |
| PUT | zastąp zasób w całości | nie | tak |
| PATCH | zmień część zasobu | nie | nie (w ogólności) |
| DELETE | usuń | nie | tak |

Idempotentność decyduje o tym, czy żądanie wolno **bezpiecznie ponowić** po timeoucie. Ponowiony POST może
utworzyć drugie zamówienie.

Kody statusu dzielą się na klasy:

- **2xx** sukces: 200 OK, 201 Created, 204 No Content.
- **3xx** przekierowanie: 301 (trwałe), 302 (tymczasowe), 304 Not Modified (użyj kopii z cache).
- **4xx** błąd **klienta**: 400 (złe żądanie), 401 (brak uwierzytelnienia), 403 (brak uprawnień), 404 (nie ma), 429 (za dużo żądań).
- **5xx** błąd **serwera**: 500 (błąd aplikacji), 502 Bad Gateway, 503 Service Unavailable, 504 Gateway Timeout.

Trzy ostatnie zwykle zwraca serwer proxy lub load balancer, a nie sama aplikacja. **502**: serwer za proxy
odpowiedział niepoprawnie albo wcale nie przyjął połączenia (np. aplikacja padła). **503**: usługa jest
niedostępna lub przeciążona. **504**: serwer za proxy nie odpowiedział na czas.

HTTP jest **bezstanowy**: każde żądanie jest niezależne. Stan (np. sesję logowania) przenoszą cookies lub tokeny w nagłówkach.

:::quiz_single{id=502-504}
question: "Nginx jako reverse proxy zwraca 504 Gateway Timeout dla jednego endpointu. Co to mówi?"
options:
  - {text: "Aplikacja za proxy przyjęła żądanie, ale nie odpowiedziała w limicie czasu proxy", correct: true}
  - {text: "Klient wysłał niepoprawne żądanie", correct: false, why: "Błędy klienta to kody 4xx."}
  - {text: "Aplikacja za proxy nie działa i odrzuca połączenia", correct: false, why: "Odrzucone połączenie lub niepoprawna odpowiedź z aplikacji dają zwykle 502 Bad Gateway."}
explanation: "504 kieruje uwagę na wolne zapytania do bazy, blokady i zbyt niskie limity czasu. 502 kieruje na proces aplikacji: czy żyje i czy słucha tam, gdzie proxy go szuka."
:::

:::quiz_multi{id=idempotentne}
question: "Które metody HTTP są idempotentne, czyli można je bezpiecznie ponowić po timeoucie?"
options:
  - {text: "GET", correct: true}
  - {text: "PUT", correct: true}
  - {text: "DELETE", correct: true}
  - {text: "POST", correct: false, why: "Powtórzony POST może wykonać akcję drugi raz, np. utworzyć drugie zamówienie. Zabezpiecza się to kluczem idempotencji."}
explanation: "Idempotentna znaczy: skutek po stronie serwera jest taki sam po jednym i po wielu identycznych żądaniach. DELETE drugi raz może zwrócić 404, ale stan serwera się nie zmienia."
:::

:::quiz_single{id=401-403}
question: "Zalogowany użytkownik bez roli administratora wywołuje `DELETE /admin/users/5`. Który kod odpowiedzi pasuje najlepiej?"
options:
  - {text: "403 Forbidden", correct: true}
  - {text: "401 Unauthorized", correct: false, why: "401 znaczy, że żądanie nie ma poprawnych danych uwierzytelniających. Tutaj wiadomo, kim jest użytkownik, tylko nie wolno mu tego robić."}
  - {text: "500 Internal Server Error", correct: false, why: "Serwer zadziałał poprawnie. Odmowa to błąd po stronie klienta, czyli klasa 4xx."}
explanation: "401: nie wiem, kim jesteś (zaloguj się). 403: wiem, kim jesteś, ale nie masz uprawnień."
:::

## HTTP/1.1, HTTP/2 i HTTP/3
Znaczenie metod, nagłówków i kodów jest takie samo we wszystkich wersjach. Różni się **sposób przesyłania**.

**HTTP/1.1** (tekstowy, na TCP). Połączenie jest utrzymywane między żądaniami (keep-alive), ale na jednym
połączeniu naraz idzie **jedno** żądanie: następne czeka na koniec poprzedniej odpowiedzi. To
**head-of-line blocking** na poziomie HTTP. Przeglądarki obchodzą to, otwierając kilka połączeń do jednego hosta (zwykle do 6).

**HTTP/2** (2015, binarny, na TCP). Jedno połączenie przenosi wiele niezależnych **strumieni** naraz
(multipleksowanie), a nagłówki są kompresowane (HPACK). Znika kolejka na poziomie HTTP. Zostaje problem
niżej: wszystkie strumienie jadą jednym połączeniem TCP, więc jeden zgubiony pakiet wstrzymuje **wszystkie**,
dopóki TCP go nie retransmituje.

**HTTP/3** (2022, na **QUIC**, czyli na UDP). QUIC sam realizuje niezawodność i kontrolę przeciążenia, ale
osobno dla każdego strumienia: zgubiony pakiet wstrzymuje tylko strumień, którego dotyczy. Do tego:

- szyfrowanie TLS 1.3 jest wbudowane w QUIC, a nawiązanie połączenia i szyfrowania to jedna runda zamiast dwóch osobnych handshake'ów,
- połączenie ma własny identyfikator, więc przetrwa zmianę adresu IP klienta (przejście z Wi-Fi na sieć komórkową).

Skąd przeglądarka wie, że serwer obsługuje HTTP/3: z nagłówka `Alt-Svc` w odpowiedzi po HTTP/1.1 lub HTTP/2
albo z rekordu DNS typu HTTPS. Jeśli UDP na porcie 443 jest po drodze zablokowany, wraca do HTTP/2.

| | HTTP/1.1 | HTTP/2 | HTTP/3 |
|---|---|---|---|
| Transport | TCP | TCP | QUIC na UDP |
| Format | tekst | binarne ramki | binarne ramki |
| Wiele żądań naraz na 1 połączeniu | nie | tak | tak |
| Zgubiony pakiet blokuje | swoje połączenie | wszystkie strumienie | jeden strumień |

:::quiz_single{id=http2-hol}
question: "Jaki problem HTTP/2 rozwiązuje dopiero HTTP/3?"
options:
  - {text: "Zgubiony pakiet TCP wstrzymuje wszystkie strumienie w połączeniu; w QUIC wstrzymuje tylko jeden", correct: true}
  - {text: "Brak możliwości wysłania kilku żądań naraz jednym połączeniem", correct: false, why: "Multipleksowanie wprowadził już HTTP/2."}
  - {text: "Brak kompresji nagłówków", correct: false, why: "HTTP/2 kompresuje nagłówki (HPACK). HTTP/3 ma własny wariant, QPACK."}
explanation: "HTTP/2 usunął blokowanie na poziomie HTTP, ale odziedziczył je po TCP. QUIC dostarcza każdy strumień niezależnie."
:::

:::true_false{id=http3-udp}
statement: "HTTP/3 działa na TCP, tak jak HTTP/2, tylko z nowszym szyfrowaniem."
answer: false
why: "HTTP/3 działa na QUIC, a QUIC na UDP. Niezawodność, kolejność w obrębie strumienia i TLS 1.3 są zrealizowane w samym QUIC."
:::

## Ćwiczenia w terminalu (na komputerze)
Potrzebujesz dostępu do internetu. Jeśli nie masz `dig`, zainstaluj pakiet `dnsutils` (`sudo apt install dnsutils`).

**a) Podstawowe zapytania:**
```bash
dig +short example.com
```
```bash
dig example.com
```
Pierwsza komenda wypisze same adresy IPv4. W drugiej znajdź `status: NOERROR` i sekcję `ANSWER SECTION`: druga
kolumna to TTL w sekundach.

**b) TTL maleje w pamięci podręcznej:**
```bash
dig example.com | grep -A2 'ANSWER SECTION'
```
Uruchom dwa razy w odstępie kilku sekund. Jeśli odpowiada Ci resolver z pamięcią podręczną, TTL za drugim razem będzie niższy.

**c) Inne typy rekordów i nieistniejąca nazwa:**
```bash
dig +short gmail.com MX
```
```bash
dig +short example.com NS
```
```bash
dig nie-ma-takiej-nazwy-12345.example.com | grep status
```
Serwery pocztowe z priorytetami, serwery autorytatywne domeny, a na końcu `status: NXDOMAIN`.

**d) Droga od korzenia:**
```bash
dig +trace example.com
```
Kolejne bloki to odpowiedzi serwerów głównych (`.`), serwerów TLD (`com.`) i serwerów autorytatywnych domeny.
W niektórych sieciach `+trace` jest blokowany.

**e) Co widzi aplikacja, a co dig:**
```bash
getent hosts localhost
```
```bash
cat /etc/resolv.conf
```
`getent` zwraca wpis z `/etc/hosts`. W `resolv.conf` zobaczysz linie `nameserver`.

**f) Żądanie i odpowiedź HTTP od środka:**
```bash
curl -v https://example.com -o /dev/null
```
Linie z `*` to informacje o połączeniu (DNS, TCP, TLS), z `>` to wysłane żądanie, a z `<` to nagłówki odpowiedzi.
Znajdź linię żądania, nagłówek `Host` i kod statusu.

**g) Same nagłówki i przekierowanie:**
```bash
curl -sI http://github.com | head -5
```
```bash
curl -sIL http://github.com | grep -i '^HTTP'
```
Pierwsza komenda pokaże kod `301` i nagłówek `Location` z adresem `https`. Druga, dzięki `-L`, pójdzie za
przekierowaniem i wypisze kolejne kody aż do `200`.

**h) Wersja HTTP i czasy poszczególnych etapów:**
```bash
curl -s -o /dev/null -w 'kod=%{http_code} http=%{http_version} dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} razem=%{time_total}\n' https://example.com
```
Czasy są liczone w sekundach od początku: DNS, potem handshake TCP, potem TLS, potem całość. Wersja to zwykle `2`.

**i) Wymuszenie wersji:**
```bash
curl -sI --http1.1 https://example.com | head -1
```
Linia statusu zaczyna się od `HTTP/1.1`. Opcja `--http3` działa tylko wtedy, gdy Twój `curl` zbudowano
z obsługą HTTP/3 (sprawdź, czy `curl --version` wymienia `HTTP3`).

## Sprawdź się

:::order{id=url-w-przegladarce}
question: "Wpisujesz `https://example.com` w przeglądarce (połączenie przez HTTP/2). Ułóż kroki w kolejności."
steps:
  - "Rozwiązanie nazwy example.com na adres IP przez DNS"
  - "Handshake TCP z serwerem na porcie 443 (SYN, SYN-ACK, ACK)"
  - "Handshake TLS: sprawdzenie certyfikatu i ustalenie kluczy"
  - "Wysłanie żądania HTTP GET / w zaszyfrowanym połączeniu"
  - "Odebranie odpowiedzi 200 z HTML i pobieranie kolejnych zasobów"
explanation: "To szkielet odpowiedzi na klasyczne pytanie rekrutacyjne. Każdy krok możesz rozwinąć: cache DNS, pule połączeń, certyfikaty, load balancer, kody odpowiedzi."
:::

:::quiz_single{id=resolver-cache}
question: "Kto wykonuje zapytania do serwerów root, TLD i autorytatywnych, gdy Twój laptop pyta o nową nazwę?"
options:
  - {text: "Resolver rekurencyjny, do którego laptop wysłał jedno zapytanie", correct: true}
  - {text: "Laptop sam odpytuje po kolei wszystkie poziomy", correct: false, why: "Zwykły klient wysyła jedno zapytanie rekurencyjne do resolvera z /etc/resolv.conf. Wyjątkiem jest `dig +trace`, który robi to sam w celach diagnostycznych."}
  - {text: "Serwer root przekazuje zapytanie dalej i odsyła gotową odpowiedź", correct: false, why: "Serwery root tylko wskazują serwery TLD. Nie rozwiązują nazw za pytającego."}
explanation: "Resolver jest też miejscem, gdzie działa pamięć podręczna, więc większość zapytań w ogóle nie dociera do serwerów autorytatywnych."
:::

:::cloze{id=klasy-kodow}
text: "Kody HTTP {{c1::4xx}} oznaczają błąd po stronie klienta, a {{c2::5xx}} błąd po stronie serwera. Przekroczenie limitu żądań to kod {{c3::429}}."
accept:
  c1: ["4XX"]
  c2: ["5XX"]
explanation: "Ten podział decyduje o reakcji: błędów 4xx nie ma sensu ponawiać bez zmiany żądania, a błędy 5xx i 429 często warto ponowić po chwili."
:::

:::flashcard{id=http-wersje}
front: "HTTP/1.1, HTTP/2 i HTTP/3: jedna kluczowa różnica każdej wersji?"
back: "HTTP/1.1: tekst na TCP, jedno żądanie naraz na połączenie. HTTP/2: binarne strumienie multipleksowane w jednym połączeniu TCP, ale zgubiony pakiet blokuje wszystkie. HTTP/3: QUIC na UDP, strumienie niezależne, TLS 1.3 wbudowany."
:::

:::flashcard{id=ttl-praktyka}
front: "Co to TTL rekordu DNS i co zrobić przed planowaną zmianą adresu?"
back: "TTL to czas w sekundach, przez który resolvery trzymają odpowiedź w pamięci podręcznej. Przed zmianą obniż TTL, odczekaj tyle, ile wynosił stary TTL, zmień rekord, a starego serwera nie wyłączaj, dopóki ruch nie zaniknie."
:::
