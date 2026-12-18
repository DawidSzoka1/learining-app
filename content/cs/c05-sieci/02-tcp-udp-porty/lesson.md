---
id: c05-sieci.l02
title: "TCP, UDP i porty"
estimated_minutes: 40
objectives:
  - "Wiem, czym jest port i co jednoznacznie identyfikuje połączenie TCP"
  - "Opisuję three-way handshake i zamknięcie połączenia"
  - "Wybieram między TCP a UDP i umiem to uzasadnić"
  - "Odróżniam „connection refused” od timeoutu i sprawdzam, kto nasłuchuje na porcie"
sources:
  - title: "RFC 9293: Transmission Control Protocol (TCP)"
    url: "https://www.rfc-editor.org/rfc/rfc9293"
    kind: docs
  - title: "RFC 768: User Datagram Protocol"
    url: "https://www.rfc-editor.org/rfc/rfc768"
    kind: docs
  - title: "man ss(8)"
    url: "https://man7.org/linux/man-pages/man8/ss.8.html"
    kind: docs
  - title: "Dokumentacja jądra Linuksa: IP sysctl (ip_local_port_range, ip_unprivileged_port_start)"
    url: "https://www.kernel.org/doc/html/latest/networking/ip-sysctl.html"
    kind: docs
---
## Porty i gniazda
Adres IP doprowadza pakiet do hosta. Na hoście działa jednak wiele programów, więc potrzebny jest drugi adres:
**port**, czyli liczba od 0 do 65535 (16 bitów). TCP i UDP mają osobne przestrzenie portów.

- **Serwer** nasłuchuje na znanym porcie: 22 (SSH), 53 (DNS), 80 (HTTP), 443 (HTTPS), 5432 (PostgreSQL), 6379 (Redis).
- **Klient** dostaje od systemu losowy port **efemeryczny** (tymczasowy). W Linuksie domyślny zakres to
  32768 do 60999 (ustawienie `net.ipv4.ip_local_port_range`).
- Porty poniżej 1024 są **uprzywilejowane**: domyślnie nasłuchiwać na nich może tylko root albo proces
  z uprawnieniem `CAP_NET_BIND_SERVICE`.

Końcówka komunikacji, czyli para adres IP i port, to **gniazdo (socket)**. Połączenie TCP jednoznacznie
określają cztery wartości:

```text
(IP klienta, port klienta, IP serwera, port serwera)
```

Dlatego jeden serwer na porcie 443 obsługuje tysiące klientów naraz: każde połączenie różni się adresem lub portem
klienta. I dlatego ten sam klient może otworzyć wiele połączeń do tego samego serwera: każde ma inny port efemeryczny.

:::quiz_single{id=czworka}
question: "Serwer WWW nasłuchuje na jednym porcie 443. Jak system odróżnia od siebie 10 000 równoczesnych połączeń?"
options:
  - {text: "Po czwórce: IP klienta, port klienta, IP serwera, port serwera", correct: true}
  - {text: "Każde połączenie dostaje po stronie serwera osobny, nowy port", correct: false, why: "Po stronie serwera wszystkie połączenia mają ten sam port 443. Różnią się adresem i portem klienta."}
  - {text: "Nie odróżnia: serwer obsługuje naraz jedno połączenie na port", correct: false, why: "Limit jednego programu dotyczy nasłuchiwania na porcie, a nie liczby połączeń przyjętych na tym porcie."}
explanation: "Liczbę połączeń z jednego klienta do jednego serwera i portu ogranicza liczba portów efemerycznych klienta. Stąd bierze się błąd wyczerpania portów przy bardzo wielu krótkich połączeniach."
:::

:::quiz_single{id=port-80}
question: "Aplikacja uruchomiona przez zwykłego użytkownika próbuje nasłuchiwać na porcie 80 i dostaje `Permission denied`. Dlaczego?"
options:
  - {text: "Porty poniżej 1024 są uprzywilejowane i domyślnie wymagają roota lub CAP_NET_BIND_SERVICE", correct: true}
  - {text: "Port 80 jest już zajęty przez inny program", correct: false, why: "Zajęty port daje inny błąd: `Address already in use`."}
  - {text: "Na porcie 80 wolno używać tylko UDP", correct: false, why: "HTTP na porcie 80 działa właśnie na TCP."}
explanation: "Typowe rozwiązania: aplikacja słucha na wysokim porcie (np. 8000), a ruch z portu 80 i 443 przekazuje do niej serwer proxy albo load balancer."
:::

## TCP: niezawodny strumień bajtów
IP niczego nie gwarantuje: pakiety mogą zginąć, przyjść dwa razy albo w złej kolejności. **TCP** (Transmission
Control Protocol) buduje na tym niezawodny, uporządkowany **strumień bajtów** między dwoma programami.

Jak to robi:

- **Numery sekwencyjne:** każdy bajt strumienia ma numer, więc odbiorca układa dane we właściwej kolejności i wykrywa braki.
- **Potwierdzenia (ACK):** odbiorca odsyła numer następnego bajtu, na który czeka.
- **Retransmisja:** jeśli potwierdzenie nie przyjdzie na czas, nadawca wysyła dane jeszcze raz.
- **Kontrola przepływu:** odbiorca ogłasza, ile danych zmieści jeszcze w buforze (okno), żeby nadawca go nie zalał.
- **Kontrola przeciążenia:** nadawca zwalnia, gdy sieć gubi pakiety.

Ważne dla programisty: TCP to strumień, a nie wiadomości. Jedno wywołanie `send` po jednej stronie nie musi
odpowiadać jednemu `recv` po drugiej. Dlatego protokoły aplikacyjne same oznaczają granice wiadomości
(HTTP robi to nagłówkiem `Content-Length`).

## Handshake i zamykanie połączenia
Zanim popłyną dane, TCP **nawiązuje połączenie** trzema segmentami. To **three-way handshake**:

1. Klient wysyła **SYN** ze swoim początkowym numerem sekwencyjnym.
2. Serwer odpowiada **SYN-ACK**: potwierdza numer klienta i podaje własny.
3. Klient wysyła **ACK**. Połączenie jest otwarte.

Handshake kosztuje jedną pełną rundę w sieci (round trip), zanim klient wyśle pierwszy bajt danych. Przy
opóźnieniu 100 ms w jedną stronę to 200 ms. Stąd biorą się pule połączeń (connection pooling) i mechanizm
keep-alive: lepiej użyć otwartego połączenia ponownie, niż za każdym razem nawiązywać nowe.

Zamknięcie jest grzeczne albo natychmiastowe:

- **FIN:** „nie mam już nic do wysłania”. Każda strona zamyka swój kierunek osobno, więc typowo widać FIN, ACK, FIN, ACK.
- **RST:** natychmiastowe zerwanie. System odsyła RST między innymi wtedy, gdy SYN przyjdzie na port, na którym nikt nie słucha.

W `tcpdump` flagi są zapisane skrótami: `[S]` to SYN, `[S.]` to SYN-ACK, `[.]` to ACK, `[F.]` to FIN z ACK,
`[R]` to RST, a `[P.]` to segment z danymi.

:::order{id=handshake}
question: "Ułóż segmenty w kolejności, od nawiązania połączenia TCP do jego zamknięcia przez klienta."
steps:
  - "Klient wysyła SYN"
  - "Serwer odpowiada SYN-ACK"
  - "Klient wysyła ACK i połączenie jest otwarte"
  - "Strony wymieniają dane i potwierdzenia"
  - "Klient wysyła FIN, serwer go potwierdza i wysyła własny FIN"
explanation: "Trzy segmenty otwierają połączenie. Zamknięcie wymaga FIN i ACK w każdym kierunku osobno."
:::

:::quiz_single{id=handshake-koszt}
question: "Mikroserwis dla każdego zapytania do bazy otwiera nowe połączenie TCP i od razu je zamyka. Baza jest w innym regionie (60 ms w jedną stronę). Co jest głównym kosztem takiego podejścia?"
options:
  - {text: "Każde zapytanie czeka dodatkowo na handshake, czyli co najmniej jedną pełną rundę (około 120 ms), zanim cokolwiek wyśle", correct: true}
  - {text: "TCP gubi dane przy krótkich połączeniach", correct: false, why: "TCP jest niezawodny niezależnie od długości połączenia."}
  - {text: "Serwer bazy może przyjąć tylko jedno połączenie na port", correct: false, why: "Na jednym porcie serwer przyjmuje wiele połączeń; odróżnia je adres i port klienta."}
explanation: "Do tego dochodzi handshake TLS i logowanie do bazy. Pula połączeń utrzymuje otwarte połączenia i płaci ten koszt tylko raz."
:::

## UDP: szybko i bez gwarancji
**UDP** (User Datagram Protocol) dodaje do IP właściwie tylko porty i sumę kontrolną. Nie ma handshake,
potwierdzeń, retransmisji ani kolejności. Wysyłasz **datagram** i tyle: może dojść, zginąć albo przyjść przed poprzednim.

| | TCP | UDP |
|---|---|---|
| Połączenie | tak, handshake | nie |
| Dostarczenie i kolejność | gwarantowane | brak gwarancji |
| Jednostka danych | strumień bajtów | osobne datagramy |
| Narzut | większy (stan, potwierdzenia) | minimalny |
| Typowe użycie | HTTP/1.1 i HTTP/2, SSH, bazy danych | DNS, transmisje głosu i wideo na żywo, gry, QUIC (HTTP/3) |

Kiedy UDP ma sens:

- gdy liczy się czas, a spóźnione dane są bezużyteczne (rozmowa głosowa: lepiej zgubić 20 ms dźwięku niż czekać na retransmisję),
- gdy wymiana to jedno krótkie pytanie i jedna odpowiedź (DNS), więc handshake kosztowałby więcej niż sama rozmowa,
- gdy aplikacja chce sama zbudować niezawodność po swojemu. Tak robi **QUIC**, na którym działa HTTP/3.

:::quiz_single{id=tcp-czy-udp}
question: "Projektujesz rozmowy głosowe na żywo. Dlaczego dźwięk zwykle przesyła się przez UDP, a nie TCP?"
options:
  - {text: "Bo spóźniony pakiet dźwięku jest bezużyteczny, a TCP wstrzymałby nowsze dane do czasu retransmisji zgubionego", correct: true}
  - {text: "Bo UDP gwarantuje dostarczenie szybciej niż TCP", correct: false, why: "UDP niczego nie gwarantuje. Jest szybszy właśnie dlatego, że nie potwierdza i nie powtarza."}
  - {text: "Bo TCP nie potrafi przesyłać danych binarnych", correct: false, why: "TCP przesyła dowolne bajty."}
explanation: "TCP dostarcza dane ściśle po kolei, więc jeden zgubiony segment blokuje wszystko za nim (head-of-line blocking). W rozmowie lepiej usłyszeć krótką przerwę niż opóźnienie."
:::

:::true_false{id=dns-udp}
statement: "UDP potwierdza odbiór każdego datagramu, tylko robi to szybciej niż TCP."
answer: false
why: "UDP nie ma potwierdzeń ani retransmisji. Jeśli aplikacja ich potrzebuje, musi zaimplementować je sama, tak jak robi to QUIC albo klient DNS ponawiający zapytanie."
:::

## Nasłuchiwanie: kto słucha i na jakim adresie
Serwer wiąże gniazdo z adresem i portem (bind), a potem nasłuchuje (listen). Adres ma duże znaczenie:

- `127.0.0.1:8000`: tylko połączenia **z tego samego komputera**.
- `0.0.0.0:8000`: połączenia na **dowolny adres** tego hosta, także z sieci.

Klasyczny błąd: aplikacja w kontenerze Dockera słucha na `127.0.0.1`. To loopback **kontenera**, więc
przekierowanie portu z hosta do niej nie dociera. W kontenerze trzeba słuchać na `0.0.0.0`. I odwrotnie:
baza danych na serwerze z publicznym adresem nie powinna słuchać na `0.0.0.0`, jeśli łączy się z nią tylko lokalna aplikacja.

Nasłuchujące gniazda pokazuje `ss`:

```bash
ss -tlnp
```

`-t` to TCP (`-u` to UDP), `-l` tylko nasłuchujące, `-n` numery zamiast nazw usług, `-p` proces (dla cudzych
procesów potrzebny jest `sudo`). Kolumna `Local Address:Port` pokaże na przykład `127.0.0.1:5432` albo `0.0.0.0:22`.

:::quiz_single{id=bind-kontener}
question: "Uruchamiasz kontener z `-p 8000:8000`. Aplikacja w środku loguje „Listening on 127.0.0.1:8000”, ale `curl localhost:8000` z hosta nie dostaje odpowiedzi. Co jest przyczyną?"
options:
  - {text: "Aplikacja słucha tylko na loopbacku kontenera; powinna słuchać na 0.0.0.0", correct: true}
  - {text: "Port 8000 jest uprzywilejowany", correct: false, why: "Uprzywilejowane są porty poniżej 1024."}
  - {text: "Docker nie obsługuje TCP na porcie 8000", correct: false, why: "Przekierowanie portów działa dla dowolnego portu TCP i UDP."}
explanation: "Ruch z hosta wchodzi do kontenera przez jego interfejs sieciowy, a nie przez loopback. Dlatego serwery deweloperskie w kontenerach uruchamia się z adresem 0.0.0.0."
:::

## Diagnoza: refused, timeout i reszta
Trzy różne objawy przy próbie połączenia mówią o trzech różnych problemach:

| Objaw | Co się dzieje w sieci | Typowa przyczyna |
|---|---|---|
| `Connection refused` (natychmiast) | host odpowiedział **RST** | host działa, ale **nikt nie słucha** na tym porcie (usługa padła, zły port, słucha tylko na 127.0.0.1) |
| Timeout (po dłuższym czekaniu) | na SYN **nikt nie odpowiada** | zapora (firewall, security group) po cichu odrzuca pakiety, host jest wyłączony albo trasa jest błędna |
| `Could not resolve host` | do połączenia w ogóle nie doszło | problem z DNS, a nie z portem |

Kolejność sprawdzania, gdy „usługa nie odpowiada”:

1. Na serwerze: czy proces działa (`systemctl status`) i **na czym słucha** (`ss -tlnp`)?
2. Na serwerze: czy odpowiada lokalnie (`curl -v http://127.0.0.1:PORT`)?
3. Z klienta: czy nazwa się rozwiązuje (`dig`) i czy port jest osiągalny (`nc -zv host port`)?
4. Jeśli lokalnie działa, a z zewnątrz jest timeout: zapora lub security group po drodze.

:::quiz_single{id=refused-timeout}
question: "`curl http://10.0.3.7:8080` kończy się natychmiast błędem „Connection refused”. Co jest najbardziej prawdopodobne?"
options:
  - {text: "Host działa i jest osiągalny, ale na porcie 8080 nic nie nasłuchuje", correct: true}
  - {text: "Zapora po cichu odrzuca pakiety", correct: false, why: "Ciche odrzucanie daje timeout po dłuższym czekaniu, a nie natychmiastową odmowę."}
  - {text: "Nazwa hosta nie rozwiązuje się w DNS", correct: false, why: "W adresie nie ma nazwy, tylko IP. Poza tym błąd DNS wygląda inaczej: „Could not resolve host”."}
explanation: "Natychmiastowa odmowa to segment RST odesłany przez system docelowy. To dobra wiadomość diagnostyczna: sieć działa, trzeba sprawdzić usługę i adres, na którym słucha."
:::

:::quiz_single{id=timeout-sg}
question: "Aplikacja na serwerze w chmurze odpowiada na `curl http://127.0.0.1:8000` z samego serwera i słucha na `0.0.0.0:8000`. Z Twojego laptopa połączenie kończy się timeoutem. Gdzie szukasz najpierw?"
options:
  - {text: "W regułach zapory lub security group dla portu 8000", correct: true}
  - {text: "W kodzie aplikacji, bo zwraca błąd", correct: false, why: "Aplikacja odpowiada lokalnie, a timeout znaczy, że pakiety w ogóle do niej nie docierają."}
  - {text: "W konfiguracji DNS", correct: false, why: "Błąd DNS pojawiłby się od razu jako problem z rozwiązaniem nazwy, a nie jako timeout połączenia."}
explanation: "Działa lokalnie, słucha na wszystkich interfejsach, z zewnątrz cisza: to typowy obraz zablokowanego portu po drodze."
:::

## Ćwiczenia w terminalu (na komputerze)
Potrzebujesz dwóch okien terminala. `tcpdump` wymaga roota.

**a) Kto nasłuchuje:**
```bash
ss -tlnp
```
Lista gniazd TCP w stanie `LISTEN` z adresem i portem. Sprawdź, które słuchają na `127.0.0.1`, a które na `0.0.0.0` lub `*`.

**b) Serwer tylko na loopbacku:**
```bash
python3 -m http.server 8090 --bind 127.0.0.1 &
```
```bash
ss -tlnp | grep 8090
```
```bash
curl -sI http://127.0.0.1:8090 | head -1
```
`ss` pokaże `127.0.0.1:8090` i proces `python3`, a `curl` linię z kodem `200`.

**c) Connection refused:**
```bash
curl http://127.0.0.1:8091
```
Natychmiastowy błąd `Failed to connect` (zależnie od wersji curl z dopiskiem `Connection refused` albo `Couldn't connect to server`), bo na porcie 8091 nikt nie słucha.

**d) Sprawdzanie portu bez wysyłania danych:**
```bash
nc -zv 127.0.0.1 8090
```
```bash
nc -zv 127.0.0.1 8091
```
Pierwsze wywołanie zgłosi sukces (`succeeded` albo `open`), drugie odmowę połączenia.

**e) Handshake na żywo.** W drugim oknie uruchom podsłuch:
```bash
sudo tcpdump -i lo -n -c 12 tcp port 8090
```
W pierwszym oknie wyślij żądanie:
```bash
curl -s http://127.0.0.1:8090 > /dev/null
```
W `tcpdump` znajdź po kolei flagi `[S]`, `[S.]`, `[.]` (handshake), potem `[P.]` (żądanie i odpowiedź HTTP)
i na końcu `[F.]` (zamknięcie). Jeśli `tcpdump` nie skończy sam, przerwij go przez Ctrl+C. Zwróć uwagę na port efemeryczny klienta: jest inny przy każdym wywołaniu `curl`.

**f) Zakres portów efemerycznych:**
```bash
cat /proc/sys/net/ipv4/ip_local_port_range
```
Domyślnie `32768 60999`.

**g) Sprzątanie:**
```bash
kill %1
```

## Sprawdź się

:::match{id=znane-porty}
question: "Dopasuj usługę do domyślnego portu"
pairs:
  - {left: "SSH", right: "22"}
  - {left: "DNS", right: "53"}
  - {left: "HTTP", right: "80"}
  - {left: "HTTPS", right: "443"}
  - {left: "PostgreSQL", right: "5432"}
explanation: "Te numery pojawiają się w regułach zapór, w security groups i w wynikach ss, więc warto znać je na pamięć."
:::

:::quiz_multi{id=tcp-gwarancje}
question: "Co zapewnia TCP, a czego nie zapewnia UDP?"
options:
  - {text: "Dostarczenie danych w tej samej kolejności, w jakiej zostały wysłane", correct: true}
  - {text: "Ponowne wysłanie zgubionych danych", correct: true}
  - {text: "Porty, czyli rozróżnienie programów na jednym hoście", correct: false, why: "Porty mają oba protokoły."}
  - {text: "Szyfrowanie przesyłanych danych", correct: false, why: "Żaden z nich nie szyfruje. Szyfrowanie dodaje dopiero TLS (albo QUIC, który ma TLS 1.3 wbudowany)."}
explanation: "TCP daje niezawodność i kolejność kosztem handshake i dodatkowego stanu. Poufność to zadanie warstwy wyżej."
:::

:::cloze{id=ss-komenda}
text: "Nasłuchujące gniazda TCP z numerami portów i nazwami procesów pokaże komenda: ss {{c1::-tlnp}}"
accept:
  c1: ["-ltnp", "-lntp", "-tnlp", "-nltp", "-plnt", "-tlpn", "-t -l -n -p"]
explanation: "t jak TCP, l jak listening, n jak numeric, p jak process. Kolejność liter nie ma znaczenia."
:::

:::flashcard{id=refused-vs-timeout}
front: "Czym różni się „Connection refused” od timeoutu połączenia?"
back: "Refused: host natychmiast odesłał RST, czyli działa, ale nikt nie słucha na tym porcie (lub słucha na innym adresie). Timeout: brak jakiejkolwiek odpowiedzi na SYN, zwykle zapora lub security group odrzucająca pakiety, wyłączony host albo zła trasa."
:::

:::flashcard{id=bind-adresy}
front: "Co znaczy nasłuchiwanie na 127.0.0.1, a co na 0.0.0.0?"
back: "127.0.0.1: tylko połączenia z tego samego hosta (lub tego samego kontenera). 0.0.0.0: wszystkie interfejsy, więc także połączenia z sieci. W kontenerze aplikacja musi słuchać na 0.0.0.0, żeby działało przekierowanie portów."
:::
