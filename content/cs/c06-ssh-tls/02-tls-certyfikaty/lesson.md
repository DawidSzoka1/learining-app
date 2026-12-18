---
id: c06-ssh-tls.l02
title: "TLS: handshake, certyfikaty i Let's Encrypt"
estimated_minutes: 45
objectives:
  - "Wymieniam trzy gwarancje TLS i wyjaśniam, po co łączy się kryptografię asymetryczną z symetryczną"
  - "Opisuję handshake TLS 1.3 i wiem, co daje forward secrecy"
  - "Wiem, co zawiera certyfikat i jak klient weryfikuje łańcuch zaufania"
  - "Rozpoznaję typowe błędy certyfikatów i rozumiem, jak Let's Encrypt wydaje i odnawia certyfikaty"
sources:
  - title: "RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3"
    url: "https://www.rfc-editor.org/rfc/rfc8446"
    kind: docs
  - title: "Let's Encrypt: Challenge Types"
    url: "https://letsencrypt.org/docs/challenge-types/"
    kind: docs
  - title: "Let's Encrypt: Decreasing Certificate Lifetimes to 45 Days (grudzień 2025)"
    url: "https://letsencrypt.org/2025/12/02/from-90-to-45.html"
    kind: article
  - title: "Let's Encrypt: 64-day certificates (październik 2026)"
    url: "https://letsencrypt.org/2026/10/07/64-day-certs.html"
    kind: article
  - title: "The Illustrated TLS 1.3 Connection"
    url: "https://tls13.xargs.org/"
    kind: article
---
## Co daje TLS
**TLS** (Transport Layer Security) to warstwa bezpieczeństwa między TCP a protokołem aplikacji. HTTPS to po
prostu HTTP wysłany przez TLS, domyślnie na porcie 443. Tak samo zabezpiecza się połączenia z bazami danych,
pocztę i komunikację między mikroserwisami. Potocznie mówi się „SSL”, ale SSL to stara, wycofana nazwa i wersje.

TLS daje trzy gwarancje:

1. **Poufność:** nikt po drodze nie odczyta danych (szyfrowanie).
2. **Integralność:** nikt nie zmieni danych niezauważenie.
3. **Uwierzytelnienie serwera:** rozmawiasz naprawdę z `example.com`, a nie z kimś, kto się pod niego podszywa. Do tego służy **certyfikat**.

Dziś używa się **TLS 1.3** (2018) i **TLS 1.2**. Wersje 1.0 i 1.1 są oficjalnie wycofane, a SSL 2 i 3 dawno złamane.

TLS łączy dwa rodzaje kryptografii, bo każdy ma inną zaletę:

- **Asymetryczna** (para kluczy: publiczny i prywatny) pozwala bezpiecznie zacząć rozmowę z kimś, kogo nie znasz:
  ustalić wspólny sekret i sprawdzić podpis. Jest jednak wolna.
- **Symetryczna** (jeden wspólny klucz, np. AES-GCM albo ChaCha20-Poly1305) jest bardzo szybka, ale obie strony muszą
  najpierw mieć ten sam klucz.

Dlatego handshake używa kryptografii asymetrycznej, żeby ustalić **klucz sesji**, a cała reszta połączenia jest szyfrowana symetrycznie.

:::quiz_single{id=sym-asym}
question: "Dlaczego TLS nie szyfruje całego ruchu kryptografią asymetryczną?"
options:
  - {text: "Bo jest dużo wolniejsza; służy tylko do ustalenia klucza sesji i uwierzytelnienia, a dane szyfruje szybki szyfr symetryczny", correct: true}
  - {text: "Bo kryptografia asymetryczna nie zapewnia poufności", correct: false, why: "Zapewnia, ale jej koszt obliczeniowy jest zbyt duży dla dużych ilości danych."}
  - {text: "Bo klucz publiczny serwera jest tajny i nie można go używać często", correct: false, why: "Klucz publiczny jest jawny: serwer wysyła go każdemu w certyfikacie."}
explanation: "Ten sam podział ról widać w SSH: klucze asymetryczne do uwierzytelnienia i ustalenia sekretu, szyfr symetryczny do samej sesji."
:::

## Handshake TLS 1.3
Po handshake'u TCP klient i serwer wykonują handshake TLS. W wersji 1.3 wymaga on **jednej rundy** (1-RTT):

1. **ClientHello.** Klient wysyła obsługiwane wersje i szyfry, swoją część wymiany kluczy (`key_share`) oraz
   **SNI**: nazwę hosta, z którym chce rozmawiać. Dzięki SNI serwer z wieloma domenami pod jednym adresem IP wie, który certyfikat pokazać.
2. **ServerHello.** Serwer wybiera szyfr i odsyła swoją część wymiany kluczy. Od tej chwili obie strony potrafią
   wyliczyć te same klucze sesji, więc **reszta handshake'u jest już zaszyfrowana**.
3. **Certificate i CertificateVerify.** Serwer wysyła łańcuch certyfikatów i **podpis** wykonany kluczem prywatnym
   z certyfikatu. Podpis dowodzi, że serwer naprawdę posiada ten klucz, a nie tylko skopiował cudzy certyfikat.
4. **Finished** z obu stron: potwierdzenie, że nikt nie zmienił wiadomości handshake'u. Klient może wysłać żądanie HTTP.

Wymiana kluczy to zawsze **efemeryczny Diffie-Hellman** (zwykle na krzywych eliptycznych, ECDHE): każda sesja ma
nową, jednorazową parę kluczy. Wynika z tego **forward secrecy**: nawet jeśli ktoś nagra dziś zaszyfrowany ruch
i za rok wykradnie klucz prywatny serwera, nie odszyfruje nagrania. Klucz z certyfikatu służy w TLS 1.3 tylko
do **podpisu**, a nie do szyfrowania klucza sesji.

W porównaniu z TLS 1.2: handshake skrócił się z dwóch rund do jednej, a stare tryby bez forward secrecy
(wymiana kluczy przez RSA) i słabe szyfry zostały usunięte.

Koszt nowego połączenia HTTPS przez TCP to więc: jedna runda na handshake TCP i jedna na TLS 1.3, zanim poleci
pierwsze żądanie. HTTP/3 łączy oba kroki w jedną rundę, bo QUIC ma TLS 1.3 wbudowany.

:::order{id=tls-handshake}
question: "Ułóż kroki nawiązania połączenia HTTPS (TCP i TLS 1.3)."
steps:
  - "Handshake TCP: SYN, SYN-ACK, ACK"
  - "ClientHello: wersje, szyfry, key_share i SNI"
  - "ServerHello z key_share; obie strony wyliczają klucze sesji"
  - "Serwer wysyła zaszyfrowany certyfikat, podpis (CertificateVerify) i Finished"
  - "Klient weryfikuje certyfikat i podpis, wysyła Finished"
  - "Klient wysyła zaszyfrowane żądanie HTTP"
explanation: "W TLS 1.3 certyfikat serwera jest już przesyłany w postaci zaszyfrowanej. Jawne pozostaje ClientHello razem z nazwą hosta w SNI."
:::

:::quiz_single{id=forward-secrecy}
question: "Atakujący nagrywał zaszyfrowany ruch do serwera przez rok, a potem wykradł klucz prywatny jego certyfikatu. Serwer używał TLS 1.3. Co może zrobić z nagraniami?"
options:
  - {text: "Nic: klucze sesji pochodziły z jednorazowych wymian ECDHE, a klucz z certyfikatu służył tylko do podpisów", correct: true}
  - {text: "Odszyfrować wszystkie nagrane sesje", correct: false, why: "Tak było przy wymianie kluczy przez RSA w starszych wersjach TLS, gdzie klucz sesji był szyfrowany kluczem publicznym serwera. TLS 1.3 usunął ten tryb."}
  - {text: "Odszyfrować tylko sesje z ostatnich 90 dni", correct: false, why: "Okres ważności certyfikatu nie ma związku z kluczami sesji."}
explanation: "To forward secrecy. Wykradziony klucz pozwala podszywać się pod serwer w przyszłości (do unieważnienia certyfikatu), ale nie odczytać przeszłego ruchu."
:::

:::true_false{id=sni-jawne}
statement: "W TLS 1.3 nazwa hosta w rozszerzeniu SNI jest standardowo wysyłana w ClientHello bez szyfrowania."
answer: true
why: "ClientHello idzie przed ustaleniem kluczy, więc SNI jest jawne. Obserwator widzi, z jaką domeną się łączysz, choć nie widzi ścieżek ani treści. Szyfrowanie SNI wymaga osobnego rozszerzenia (Encrypted Client Hello)."
:::

## Certyfikat: co jest w środku
**Certyfikat** (format X.509) to dokument, który wiąże **klucz publiczny** z **nazwą** i jest **podpisany**
przez wystawcę. Najważniejsze pola:

| Pole | Znaczenie |
|---|---|
| Subject | dla kogo wystawiono |
| **Subject Alternative Name (SAN)** | lista nazw DNS, dla których certyfikat jest ważny, np. `example.com`, `*.example.com` |
| Issuer | kto wystawił (urząd certyfikacji, CA) |
| Not Before, Not After | okres ważności |
| Public Key | klucz publiczny właściciela |
| Signature | podpis wystawcy pod całością |

Fakty, które przydają się w pracy:

- Klient porównuje nazwę z adresu z listą **SAN**. Pole CN w Subject nie jest już do tego używane.
- Wildcard `*.example.com` obejmuje `api.example.com`, ale **nie** obejmuje `example.com` ani `a.b.example.com` (gwiazdka zastępuje dokładnie jeden człon).
- Certyfikat jest **jawny**. Tajny jest tylko klucz prywatny, który leży na serwerze w osobnym pliku.
- Certyfikat potwierdza tożsamość, a nie uczciwość: strona phishingowa też może mieć poprawny certyfikat dla własnej domeny.

Oglądanie certyfikatu serwera z terminala:

```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

:::quiz_single{id=wildcard}
question: "Certyfikat ma w SAN tylko wpis `*.example.com`. Dla których nazw przeglądarka go zaakceptuje?"
options:
  - {text: "Dla `api.example.com`, ale nie dla `example.com` ani `v1.api.example.com`", correct: true}
  - {text: "Dla `example.com` i wszystkich subdomen dowolnej głębokości", correct: false, why: "Gwiazdka zastępuje dokładnie jeden człon nazwy. Sama domena i głębsze poziomy wymagają osobnych wpisów."}
  - {text: "Tylko dla nazwy zapisanej dosłownie jako `*.example.com`", correct: false, why: "Gwiazdka jest wzorcem i pasuje do dowolnego pojedynczego członu, np. api albo www."}
explanation: "Dlatego certyfikaty wildcard wystawia się zwykle z dwoma wpisami SAN: `example.com` i `*.example.com`."
:::

## Łańcuch zaufania
Skąd klient wie, że certyfikatowi można ufać? Bo podpisał go ktoś, komu klient **już ufa**.

```text
Certyfikat główny (root CA)        w magazynie zaufanych certyfikatów systemu lub przeglądarki
        │ podpisuje
Certyfikat pośredni (intermediate) wysyłany przez serwer
        │ podpisuje
Certyfikat serwera (leaf)          wysyłany przez serwer
```

- **Root CA** to certyfikat podpisany sam przez siebie. Zaufanie do niego nie wynika z podpisu, tylko z tego, że
  dostawca systemu lub przeglądarki umieścił go w **magazynie zaufanych certyfikatów** (trust store). W Ubuntu to
  pakiet `ca-certificates` i katalog `/etc/ssl/certs`.
- Klucze rootów są trzymane offline. Na co dzień podpisują nimi tylko **certyfikaty pośrednie**, a dopiero te
  podpisują certyfikaty serwerów. Przejęcie certyfikatu pośredniego da się naprawić bez wymiany roota.
- Klient buduje łańcuch od certyfikatu serwera w górę i sprawdza każdy podpis, aż dojdzie do roota, którego ma w magazynie.

Wniosek dla administratora: **serwer musi wysyłać certyfikat serwera razem z certyfikatami pośrednimi.** Roota
wysyłać nie trzeba, bo klient i tak musi mieć go u siebie. W plikach Let's Encrypt odpowiada temu `fullchain.pem`
(certyfikat serwera i pośrednie), a nie sam `cert.pem`.

Własne CA: firmy często mają wewnętrzny urząd certyfikacji dla usług wewnętrznych. Wtedy jego root trzeba dodać
do magazynu zaufanych na każdej maszynie i w każdym obrazie kontenera, który ma się z tymi usługami łączyć.

:::quiz_single{id=brak-posredniego}
question: "Strona działa w przeglądarce, ale `curl` i skrypt w Pythonie zgłaszają `unable to get local issuer certificate`. Certyfikat jest ważny i wystawiony przez publiczne CA. Co jest najbardziej prawdopodobne?"
options:
  - {text: "Serwer wysyła tylko certyfikat serwera, bez certyfikatu pośredniego", correct: true}
  - {text: "Certyfikat wygasł", correct: false, why: "Wygaśnięcie daje inny komunikat (`certificate has expired`) i przeglądarka też by je zgłosiła."}
  - {text: "Nazwa hosta nie zgadza się z SAN", correct: false, why: "To inny błąd (brak pasującej nazwy) i przeglądarka również by go pokazała."}
explanation: "Przeglądarki często same uzupełniają brakujący certyfikat pośredni (z pamięci lub pobierając go), a curl i biblioteki tego nie robią. Naprawa: skonfigurować serwer z pełnym łańcuchem (fullchain)."
:::

:::quiz_multi{id=lancuch-fakty}
question: "Które zdania o łańcuchu zaufania są prawdziwe?"
options:
  - {text: "Certyfikat root jest podpisany sam przez siebie, a ufamy mu, bo jest w magazynie zaufanych certyfikatów", correct: true}
  - {text: "Serwer powinien wysyłać certyfikat serwera i certyfikaty pośrednie", correct: true}
  - {text: "Serwer musi wysyłać klientowi także klucz prywatny, żeby klient mógł sprawdzić podpis", correct: false, why: "Podpis sprawdza się kluczem publicznym z certyfikatu. Klucz prywatny nigdy nie opuszcza serwera."}
  - {text: "Certyfikaty serwerów są podpisywane bezpośrednio kluczem root CA", correct: false, why: "Publiczne CA podpisują certyfikaty serwerów kluczami certyfikatów pośrednich. Klucze rootów są trzymane offline."}
explanation: "Łańcuch: serwer, pośredni, root. Każde ogniwo jest podpisane przez następne, a ostatnie musi być znane klientowi z góry."
:::

## Co sprawdza klient i co się psuje
Przy każdym połączeniu klient sprawdza cztery rzeczy:

1. Czy łańcuch podpisów prowadzi do zaufanego roota.
2. Czy bieżąca data mieści się między Not Before a Not After dla każdego certyfikatu w łańcuchu.
3. Czy nazwa hosta z adresu pasuje do wpisu w SAN.
4. Czy serwer posiada klucz prywatny (podpis CertificateVerify). Dodatkowo klient może sprawdzić, czy certyfikat nie został unieważniony.

Typowe błędy i ich przyczyny:

| Komunikat (curl lub openssl) | Przyczyna |
|---|---|
| `certificate has expired` | certyfikat wygasł, bo odnowienie nie zadziałało. Zdarza się też przy błędnym zegarze klienta |
| `no alternative certificate subject name matches` | nazwa hosta nie pasuje do SAN: zły certyfikat, zły wirtualny host albo połączenie po adresie IP |
| `self-signed certificate` | certyfikat podpisany sam przez siebie, spoza magazynu zaufanych |
| `unable to get local issuer certificate` | brak certyfikatu pośredniego w odpowiedzi serwera albo nieznane (np. firmowe) CA |

Czego **nie robić**: `curl -k` (`--insecure`) i `verify=False` w Pythonie wyłączają sprawdzanie certyfikatu.
Szyfrowanie zostaje, ale nie wiesz, z kim rozmawiasz. To dopuszczalne najwyżej w krótkim teście diagnostycznym,
nigdy w kodzie produkcyjnym. Poprawne rozwiązanie to naprawić certyfikat albo wskazać właściwe CA (`curl --cacert`).

Dwa pojęcia z architektury:

- **Terminacja TLS:** load balancer lub reverse proxy odszyfrowuje ruch i przekazuje go dalej do aplikacji.
  Certyfikat jest wtedy na balancerze, a nie w aplikacji.
- **mTLS (mutual TLS):** także **klient** przedstawia certyfikat, a serwer go weryfikuje. Tak uwierzytelniają się
  wzajemnie usługi w service mesh.

:::quiz_single{id=curl-k}
question: "Skrypt wdrożeniowy woła wewnętrzne API przez `curl -k https://api.internal/...`, bo „inaczej nie działa”. Co jest nie tak?"
options:
  - {text: "-k wyłącza weryfikację certyfikatu, więc skrypt połączy się z każdym, kto podszyje się pod api.internal", correct: true}
  - {text: "-k wyłącza szyfrowanie i dane idą jawnym tekstem", correct: false, why: "Szyfrowanie nadal działa. Znika uwierzytelnienie serwera, czyli nie wiadomo, z kim jest zaszyfrowane połączenie."}
  - {text: "Nic, w sieci wewnętrznej weryfikacja certyfikatów nie jest potrzebna", correct: false, why: "Sieć wewnętrzna nie jest z założenia bezpieczna. Poprawne rozwiązanie to dodać firmowe CA do zaufanych albo wskazać je przez --cacert."}
explanation: "Szyfrowanie bez uwierzytelnienia nie chroni przed atakiem man-in-the-middle."
:::

## Let's Encrypt i ACME
**Let's Encrypt** to darmowy, publiczny urząd certyfikacji. Wydaje certyfikaty automatycznie, przez protokół
**ACME**. Program kliencki (np. Certbot, acme.sh, Caddy, Traefik albo cert-manager w Kubernetes) robi wszystko sam:

1. Tworzy klucz konta i prosi o certyfikat dla domeny.
2. Let's Encrypt daje **wyzwanie** (challenge): „udowodnij, że kontrolujesz tę domenę”.
3. Klient spełnia wyzwanie, Let's Encrypt je sprawdza.
4. Klient wysyła żądanie podpisania (CSR) ze swoim kluczem publicznym i odbiera podpisany certyfikat.

Rodzaje wyzwań:

| Wyzwanie | Jak udowadniasz kontrolę | Uwagi |
|---|---|---|
| **HTTP-01** | plik pod `http://DOMENA/.well-known/acme-challenge/TOKEN` | wymaga portu 80 otwartego z internetu; bez wildcardów |
| **DNS-01** | rekord TXT `_acme-challenge.DOMENA` | jedyna metoda dla certyfikatów wildcard; działa bez serwera dostępnego z internetu; wymaga API dostawcy DNS |
| **TLS-ALPN-01** | specjalna odpowiedź TLS na porcie 443 | bez wildcardów; używana głównie przez serwery proxy |

Let's Encrypt potwierdza tylko **kontrolę nad domeną** (certyfikat typu DV). Nie sprawdza, kim jest właściciel.

**Krótki czas życia i odnawianie.** Certyfikaty Let's Encrypt są celowo krótkie: krótszy czas ogranicza
szkody po wycieku klucza i wymusza automatyzację. Stan na grudzień 2026:

- domyślnie certyfikat jest ważny **90 dni**,
- od **10 lutego 2027** nowe i odnawiane certyfikaty będą ważne **64 dni**,
- od **16 lutego 2028** będzie to **45 dni**. Na życzenie dostępne są już teraz certyfikaty 45-dniowe i 6-dniowe.

To część zmiany w całej branży: reguły dla publicznych CA ograniczają maksymalną ważność certyfikatów TLS
(od 15 marca 2026 do 200 dni, a w kolejnych latach coraz mniej).

Wniosek praktyczny: **odnawianie musi być automatyczne i monitorowane.** Let's Encrypt zaleca, żeby klient
korzystał z ARI (ACME Renewal Information) albo odnawiał po mniej więcej dwóch trzecich okresu ważności.
Sztywne „odnów co 60 dni” przestanie wystarczać. Wygasły certyfikat to jedna z najczęstszych przyczyn awarii,
której da się w pełni uniknąć, dlatego warto mieć alert na datę wygaśnięcia.

:::quiz_single{id=wildcard-dns01}
question: "Potrzebujesz certyfikatu Let's Encrypt dla `*.example.com`. Którego wyzwania musisz użyć?"
options:
  - {text: "DNS-01, czyli rekord TXT `_acme-challenge.example.com`", correct: true}
  - {text: "HTTP-01, czyli plik w `/.well-known/acme-challenge/`", correct: false, why: "HTTP-01 potwierdza jedną konkretną nazwę i nie pozwala na wildcardy."}
  - {text: "Dowolnego, typ wyzwania nie ma znaczenia", correct: false, why: "Let's Encrypt wydaje certyfikaty wildcard wyłącznie po wyzwaniu DNS-01."}
explanation: "Kontrola nad strefą DNS dowodzi kontroli nad wszystkimi subdomenami. Kontrola nad jednym serwerem HTTP dowodzi tylko jednej nazwy."
:::

:::quiz_single{id=http01-port}
question: "Certbot z wyzwaniem HTTP-01 kończy się błędem, a serwer ma w zaporze otwarty tylko port 443. Dlaczego?"
options:
  - {text: "HTTP-01 jest sprawdzane wyłącznie na porcie 80, więc Let's Encrypt nie może pobrać pliku wyzwania", correct: true}
  - {text: "Let's Encrypt wymaga otwartego portu 22 do weryfikacji", correct: false, why: "SSH nie bierze udziału w żadnym wyzwaniu ACME."}
  - {text: "Certyfikaty wydaje się tylko domenom, które mają już ważny certyfikat", correct: false, why: "Pierwszy certyfikat można uzyskać bez wcześniejszego. Wyzwanie HTTP-01 idzie zwykłym HTTP."}
explanation: "Rozwiązania: otworzyć port 80 (i przekierowywać resztę ruchu na HTTPS) albo użyć DNS-01 lub TLS-ALPN-01."
:::

## Ćwiczenia w terminalu (na komputerze)
Ćwiczenia a do f działają bez internetu: budujesz własne małe CA. Pracuj w pustym katalogu:
`mkdir -p ~/cw-tls && cd ~/cw-tls`.

**a) Własne CA (root podpisany sam przez siebie):**
```bash
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -keyout ca.key -out ca.pem -days 30 -subj "/CN=Moje CA"
```
Powstają `ca.key` (klucz prywatny CA) i `ca.pem` (certyfikat root).

**b) Klucz i żądanie podpisania (CSR) dla serwera, potem podpis CA:**
```bash
openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -keyout srv.key -out srv.csr -subj "/CN=localhost"
```
```bash
printf 'subjectAltName=DNS:localhost\n' > san.ext
```
```bash
openssl x509 -req -in srv.csr -CA ca.pem -CAkey ca.key -CAcreateserial -out srv.pem -days 7 -extfile san.ext
```
Ostatnia komenda wypisze `Certificate request self-signature ok`. Plik `srv.pem` to certyfikat serwera podpisany przez Twoje CA.

**c) Obejrzyj certyfikat:**
```bash
openssl x509 -in srv.pem -noout -subject -issuer -dates -ext subjectAltName
```
Subject to `localhost`, issuer to `Moje CA`, ważność 7 dni, a w SAN jest `DNS:localhost`.

**d) Weryfikacja łańcucha:**
```bash
openssl verify -CAfile ca.pem srv.pem
```
```bash
openssl verify srv.pem
```
Pierwsza komenda wypisze `srv.pem: OK`. Druga zgłosi `unable to get local issuer certificate`, bo Twojego CA
nie ma w systemowym magazynie zaufanych.

**e) Serwer TLS i klient:**
```bash
openssl s_server -accept 8443 -cert srv.pem -key srv.key -www > /dev/null 2>&1 &
```
```bash
curl https://localhost:8443
```
```bash
curl -s --cacert ca.pem https://localhost:8443 -o /dev/null -w 'kod=%{http_code}\n'
```
Pierwszy `curl` odmawia (`unable to get local issuer certificate`), drugi ufa Twojemu CA i wypisuje `kod=200`.

**f) Nazwa musi pasować do SAN, a handshake widać w -v:**
```bash
curl --cacert ca.pem https://127.0.0.1:8443
```
```bash
curl -sv --cacert ca.pem https://localhost:8443 -o /dev/null 2>&1 | grep -E 'SSL connection|subject:|issuer:|expire date|subjectAltName'
```
Pierwsza komenda zgłosi brak pasującej nazwy, bo w SAN jest `localhost`, a nie `127.0.0.1`. Druga pokaże wersję
`TLSv1.3`, szyfr, subject, issuer i datę wygaśnięcia. Zatrzymaj serwer:
```bash
kill %1
```

**g) Prawdziwy serwer (wymaga internetu):**
```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```
```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | grep -E ' s:| i:|Verify return code'
```
Pierwsza komenda pokaże pola certyfikatu serwera. Druga pokaże łańcuch: w każdej parze `s:` to właściciel
certyfikatu, a `i:` to wystawca. Na końcu powinno być `Verify return code: 0 (ok)`.

**h) Ile dni do wygaśnięcia:**
```bash
openssl x509 -in srv.pem -noout -checkend 864000 && echo "ważny dłużej niż 10 dni" || echo "wygasa w ciągu 10 dni"
```
`-checkend` przyjmuje sekundy. Certyfikat z ćwiczenia jest ważny 7 dni, więc zobaczysz `Certificate will expire` i drugi komunikat. Na tym
samym pomyśle opiera się prosty monitoring wygasania.

## Sprawdź się

:::match{id=bledy-tls}
question: "Dopasuj komunikat błędu do najbardziej prawdopodobnej przyczyny"
pairs:
  - {left: "certificate has expired", right: "nie zadziałało automatyczne odnawianie certyfikatu"}
  - {left: "no alternative certificate subject name matches", right: "nazwa w adresie nie występuje w SAN certyfikatu"}
  - {left: "self-signed certificate", right: "certyfikat podpisany sam przez siebie, spoza magazynu zaufanych"}
  - {left: "unable to get local issuer certificate", right: "serwer nie wysyła certyfikatu pośredniego albo CA jest nieznane klientowi"}
explanation: "Każdy komunikat odpowiada innemu punktowi weryfikacji: dacie, nazwie albo łańcuchowi zaufania."
:::

:::cloze{id=tls-rundy}
text: "Handshake TLS 1.3 wymaga {{c1::jednej}} rundy, a TLS 1.2 wymagał {{c2::dwóch}}. Wymiana kluczy w TLS 1.3 jest zawsze efemeryczna, co daje własność nazywaną forward {{c3::secrecy}}."
accept:
  c1: ["1", "jedna"]
  c2: ["2", "dwie"]
explanation: "Jedna runda mniej to realny zysk przy każdym nowym połączeniu. Forward secrecy chroni nagrany ruch przed późniejszym wyciekiem klucza serwera."
:::

:::quiz_single{id=fullchain}
question: "Konfigurujesz nginx z certyfikatem z Let's Encrypt. Który plik podajesz jako certyfikat?"
options:
  - {text: "`fullchain.pem`, czyli certyfikat serwera razem z certyfikatami pośrednimi", correct: true}
  - {text: "`cert.pem`, czyli sam certyfikat serwera", correct: false, why: "Bez certyfikatu pośredniego część klientów (curl, biblioteki HTTP) nie zbuduje łańcucha i odrzuci połączenie."}
  - {text: "`privkey.pem`", correct: false, why: "To klucz prywatny. Podaje się go w osobnej dyrektywie i nigdy nie wysyła klientom."}
explanation: "Serwer ma wysyłać wszystko poza rootem: certyfikat serwera i pośrednie."
:::

:::flashcard{id=le-waznosc}
front: "Jak długo ważne są certyfikaty Let's Encrypt i co z tego wynika? (stan na grudzień 2026)"
back: "Domyślnie 90 dni; od 10 lutego 2027 będzie to 64 dni, a od 16 lutego 2028 45 dni. Wniosek: odnawianie musi być w pełni automatyczne (ARI albo po około 2/3 okresu ważności) i monitorowane alertem na datę wygaśnięcia."
:::
