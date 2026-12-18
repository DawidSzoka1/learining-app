---
id: c05-sieci.l01
title: "Model TCP/IP, adresy IP i podsieci"
estimated_minutes: 40
objectives:
  - "Wymieniam warstwy modelu TCP/IP i wiem, co znaczy „L4” i „L7”"
  - "Czytam zapis CIDR i liczę rozmiar podsieci, adres sieci i broadcast"
  - "Rozpoznaję adresy prywatne, loopback i rozumiem, po co jest NAT"
  - "Wiem, jak host decyduje, czy wysłać pakiet bezpośrednio, czy przez bramę"
sources:
  - title: "RFC 1918: Address Allocation for Private Internets"
    url: "https://www.rfc-editor.org/rfc/rfc1918"
    kind: docs
  - title: "RFC 4632: Classless Inter-domain Routing (CIDR)"
    url: "https://www.rfc-editor.org/rfc/rfc4632"
    kind: docs
  - title: "Dokumentacja Pythona: moduł ipaddress"
    url: "https://docs.python.org/3/library/ipaddress.html"
    kind: docs
  - title: "man ip-route(8)"
    url: "https://man7.org/linux/man-pages/man8/ip-route.8.html"
    kind: docs
---
## Warstwy: kto za co odpowiada
Sieć jest zbudowana z warstw. Każda rozwiązuje jeden problem i korzysta z warstwy pod sobą. Model TCP/IP ma cztery:

| Warstwa | Zadanie | Przykłady | Adres |
|---|---|---|---|
| Aplikacji | co znaczą przesyłane dane | HTTP, DNS, SSH, TLS | nazwa, URL |
| Transportowa | dostarczenie danych do konkretnego **programu** | TCP, UDP | port |
| Internetowa | dostarczenie pakietu do konkretnego **hosta**, także przez wiele sieci | IP | adres IP |
| Łącza | przesłanie ramki w **jednej** sieci lokalnej | Ethernet, Wi-Fi | adres MAC |

Dane schodzą w dół i każda warstwa dokleja swój nagłówek. To **enkapsulacja**: żądanie HTTP jest pakowane
w segment TCP, ten w pakiet IP, a ten w ramkę Ethernet. Po drugiej stronie nagłówki są zdejmowane w odwrotnej kolejności.

Obok istnieje siedmiowarstwowy model OSI. W praktyce używa się z niego głównie **numerów**:
L2 to łącze, L3 to IP, **L4** to TCP/UDP, a **L7** to aplikacja. Stąd nazwy „load balancer L4” (widzi tylko
adresy IP i porty) i „load balancer L7” (rozumie HTTP: ścieżki, nagłówki, cookies).

:::match{id=warstwy}
question: "Dopasuj protokół lub pojęcie do warstwy modelu TCP/IP"
pairs:
  - {left: "HTTP i DNS", right: "warstwa aplikacji"}
  - {left: "TCP i UDP (porty)", right: "warstwa transportowa"}
  - {left: "IP (adresy i routing)", right: "warstwa internetowa"}
  - {left: "Ethernet i Wi-Fi (adresy MAC)", right: "warstwa łącza"}
explanation: "Port wskazuje program, adres IP wskazuje hosta, a adres MAC wskazuje kartę sieciową w sieci lokalnej."
:::

:::quiz_single{id=l4-l7}
question: "Load balancer ma kierować żądania `/api/*` do jednej grupy serwerów, a resztę do drugiej. Na której warstwie musi działać?"
options:
  - {text: "L7, bo ścieżka URL jest częścią żądania HTTP", correct: true}
  - {text: "L4, bo wystarczy numer portu", correct: false, why: "Na L4 widać tylko adresy IP i porty. Oba rodzaje żądań przychodzą na ten sam port 443."}
  - {text: "L3, bo decyduje adres IP klienta", correct: false, why: "Adres klienta nie mówi nic o ścieżce, o którą klient prosi."}
explanation: "Balancer L7 kończy połączenie, czyta żądanie HTTP i dopiero wtedy wybiera serwer. Balancer L4 tylko przekazuje połączenia TCP lub datagramy UDP."
:::

## Adres IPv4 i zapis CIDR
Adres **IPv4** to 32 bity zapisane jako cztery liczby od 0 do 255, np. `192.168.1.70`. Każda liczba to 8 bitów (oktet).

Adres dzieli się na dwie części: **część sieci** (wspólna dla wszystkich hostów w podsieci) i **część hosta**.
Granicę wyznacza **prefiks** w zapisie **CIDR**: `192.168.1.0/24` znaczy „pierwsze 24 bity to sieć”. To samo
można zapisać **maską** `255.255.255.0`, czyli 24 jedynki i 8 zer.

Liczba adresów w podsieci z prefiksem `/n` to **2 do potęgi (32 − n)**:

| Prefiks | Maska | Liczba adresów |
|---|---|---|
| `/8` | 255.0.0.0 | 16 777 216 |
| `/16` | 255.255.0.0 | 65 536 |
| `/24` | 255.255.255.0 | 256 |
| `/26` | 255.255.255.192 | 64 |
| `/28` | 255.255.255.240 | 16 |
| `/32` | 255.255.255.255 | 1 (pojedynczy host) |

Zasada do zapamiętania: **każdy bit prefiksu więcej dzieli podsieć na pół**. `/24` to 256 adresów, `/25` to 128, `/26` to 64.

W klasycznej podsieci dwa adresy są zarezerwowane: pierwszy to **adres sieci** (same zera w części hosta),
a ostatni to **broadcast** (same jedynki; pakiet do wszystkich w podsieci). Dlatego w `/24` hostom można
przydzielić 254 adresy, a nie 256.

:::quiz_single{id=ile-adresow}
question: "Ile adresów IP zawiera podsieć `10.0.0.0/22`?"
options:
  - {text: "1024", correct: true}
  - {text: "512", correct: false, why: "512 adresów ma /23. Na część hosta w /22 zostaje 10 bitów, a 2 do potęgi 10 to 1024."}
  - {text: "4096", correct: false, why: "4096 adresów ma /20 (12 bitów hosta)."}
  - {text: "256", correct: false, why: "256 adresów ma /24."}
explanation: "32 − 22 = 10 bitów na hosty, czyli 1024 adresy: od 10.0.0.0 do 10.0.3.255."
:::

## Liczenie podsieci krok po kroku
Pytanie z rozmowy: „Czy `192.168.1.70` należy do `192.168.1.0/26`?”.

1. `/26` to 64 adresy (2 do potęgi 6).
2. Podsieci `/26` wewnątrz `192.168.1.0/24` zaczynają się więc co 64: od `.0`, `.64`, `.128` i `.192`.
3. Podsieć `192.168.1.0/26` obejmuje adresy od `.0` do `.63`. Adres `.70` leży w następnej: `192.168.1.64/26`
   (od `.64` do `.127`).

Odpowiedź: nie należy. Adres sieci dla `.70` to `192.168.1.64`, a broadcast to `192.168.1.127`.

Nie musisz liczyć w pamięci podczas pracy. Python ma do tego moduł `ipaddress`:

```python
import ipaddress
n = ipaddress.ip_network("192.168.1.64/26")
print(n.num_addresses, n.broadcast_address)   # 64 192.168.1.127
print(ipaddress.ip_address("192.168.1.70") in n)   # True
```

Po co to w pracy: w chmurze (AWS VPC, sieci Kubernetes) sam wybierasz zakresy CIDR. Zakresy dwóch sieci, które
mają się ze sobą łączyć, **nie mogą się nakładać**, a zbyt mała podsieć po prostu skończy się przy skalowaniu.

:::code_output{id=ipaddress-siec}
question: "Co wypisze ten kod?"
code: |
  import ipaddress
  i = ipaddress.ip_interface("10.20.30.40/20")
  print(i.network)
answer: "10.20.16.0/20"
distractors:
  - "10.20.30.0/20"
  - "10.20.0.0/20"
  - "10.20.30.40/20"
why: "Prefiks /20 zostawia 12 bitów hosta, czyli podsieci po 4096 adresów. W trzecim oktecie zaczynają się co 16: 0, 16, 32. Liczba 30 mieści się między 16 a 31, więc siecią jest 10.20.16.0/20."
:::

:::code_output{id=ipaddress-nalezy}
question: "Co wypisze ten kod?"
code: |
  import ipaddress
  n = ipaddress.ip_network("192.168.1.0/26")
  print(n.broadcast_address)
  print(ipaddress.ip_address("192.168.1.70") in n)
answer: |
  192.168.1.63
  False
distractors:
  - "192.168.1.255\nTrue"
  - "192.168.1.63\nTrue"
  - "192.168.1.64\nFalse"
why: "/26 to 64 adresy, więc podsieć obejmuje .0 do .63, a broadcast to ostatni adres, czyli .63. Adres .70 leży już w kolejnej podsieci 192.168.1.64/26."
:::

## Adresy prywatne, NAT i loopback
Adresów IPv4 jest tylko około 4,3 miliarda, więc nie każdy komputer ma adres publiczny. Trzy zakresy
(RFC 1918) są **prywatne**: wolno ich używać w dowolnej sieci wewnętrznej, ale nie są trasowane w internecie.

| Zakres | Zapis CIDR |
|---|---|
| 10.0.0.0 do 10.255.255.255 | `10.0.0.0/8` |
| 172.16.0.0 do 172.31.255.255 | `172.16.0.0/12` |
| 192.168.0.0 do 192.168.255.255 | `192.168.0.0/16` |

Żeby host z adresem prywatnym mógł połączyć się z internetem, router robi **NAT** (Network Address Translation):
podmienia w wychodzących pakietach prywatny adres źródłowy na swój publiczny i zapamiętuje, do kogo ma
skierować odpowiedzi. Tak działa domowy router i brama NAT w chmurze. Skutek: z zewnątrz nie da się samemu
rozpocząć połączenia do hosta za NAT-em, jeśli nikt nie skonfigurował przekierowania portów.

Inne adresy specjalne:

- `127.0.0.0/8`, zwykle `127.0.0.1` (**loopback**, `localhost`): „ten sam komputer”. Pakiety nie wychodzą na kabel.
- `0.0.0.0` przy nasłuchiwaniu: „wszystkie interfejsy tego hosta” (więcej w następnej lekcji).
- `169.254.0.0/16`: adresy link-local. W chmurach pod `169.254.169.254` działa usługa metadanych instancji.

**IPv6** rozwiązuje problem braku adresów: ma 128 bitów, zapis szesnastkowy z dwukropkami (np. `2001:db8::1`),
loopback to `::1`. Prefiksy zapisuje się tak samo, np. `/64`.

:::quiz_multi{id=prywatne}
question: "Które adresy należą do zakresów prywatnych z RFC 1918?"
options:
  - {text: "10.200.3.4", correct: true}
  - {text: "172.20.5.1", correct: true}
  - {text: "192.168.100.7", correct: true}
  - {text: "172.32.0.1", correct: false, why: "Zakres prywatny 172.16.0.0/12 kończy się na 172.31.255.255. Adres 172.32.0.1 jest już publiczny."}
  - {text: "8.8.8.8", correct: false, why: "To publiczny adres serwera DNS Google."}
explanation: "Prefiks /12 obejmuje drugi oktet od 16 do 31. To najczęściej mylony z trzech zakresów."
:::

:::quiz_single{id=nat}
question: "Serwer w prywatnej podsieci chmury (adres 10.0.2.15, bez adresu publicznego) pobiera pakiety z internetu przez bramę NAT. Co widzi zewnętrzny serwer jako adres źródłowy połączenia?"
options:
  - {text: "Publiczny adres bramy NAT", correct: true}
  - {text: "10.0.2.15", correct: false, why: "Adresy prywatne nie są trasowane w internecie. Odpowiedź nie miałaby jak wrócić."}
  - {text: "127.0.0.1", correct: false, why: "Loopback oznacza zawsze lokalny komputer i nigdy nie pojawia się jako źródło pakietu z sieci."}
explanation: "NAT podmienia adres źródłowy na publiczny i pamięta mapowanie, żeby odesłać odpowiedź do właściwego hosta. Połączenia przychodzące z internetu do takiego serwera nie są możliwe bez dodatkowej konfiguracji."
:::

## Routing: bezpośrednio czy przez bramę
Host przy każdym wysyłanym pakiecie zadaje sobie jedno pytanie: **czy adres docelowy jest w mojej podsieci?**

- **Tak:** wysyła ramkę bezpośrednio do odbiorcy w sieci lokalnej. Adres MAC odbiorcy poznaje przez protokół **ARP**
  („kto ma ten adres IP?”).
- **Nie:** wysyła pakiet do **bramy domyślnej** (default gateway), czyli routera, który wie, co dalej.

Decyzję podejmuje na podstawie **tablicy tras** (routing table). Pokazuje ją `ip route`:

```text
default via 192.168.1.1 dev eth0
192.168.1.0/24 dev eth0 proto kernel scope link src 192.168.1.70
```

Druga linia: sieć `192.168.1.0/24` jest osiągalna bezpośrednio przez interfejs `eth0`. Pierwsza linia: wszystko
inne (`default`, czyli `0.0.0.0/0`) idzie przez router `192.168.1.1`. Gdy pasuje kilka tras, wygrywa
**najdłuższy prefiks** (longest prefix match), czyli trasa najbardziej szczegółowa.

Po drodze pakiet przechodzi przez wiele routerów. Każdy zmniejsza pole **TTL** w nagłówku IP o 1, a przy zerze
pakiet jest odrzucany. Dzięki temu pakiety nie krążą w nieskończoność, a `traceroute` potrafi pokazać kolejne routery.

:::quiz_single{id=longest-prefix}
question: "Tablica tras ma wpisy `default via 10.0.0.1`, `10.1.0.0/16 via 10.0.0.2` i `10.1.2.0/24 via 10.0.0.3`. Dokąd trafi pakiet do `10.1.2.9`?"
options:
  - {text: "Do 10.0.0.3, bo trasa /24 jest najbardziej szczegółowa", correct: true}
  - {text: "Do 10.0.0.2, bo ta trasa jest wyżej na liście", correct: false, why: "Kolejność wpisów nie ma znaczenia. Wygrywa najdłuższy pasujący prefiks."}
  - {text: "Do 10.0.0.1, bo trasa domyślna pasuje do wszystkiego", correct: false, why: "Trasa domyślna to prefiks /0, czyli najkrótszy możliwy. Jest używana tylko wtedy, gdy nic dokładniejszego nie pasuje."}
explanation: "Adres pasuje do wszystkich trzech tras. Zasada longest prefix match wybiera /24."
:::

:::quiz_single{id=brama}
question: "Host ma adres `192.168.1.70/24` i bramę domyślną `192.168.1.1`. Wysyła pakiet do `192.168.2.5`. Co zrobi?"
options:
  - {text: "Wyśle pakiet do bramy 192.168.1.1, bo adres docelowy jest poza jego podsiecią", correct: true}
  - {text: "Zapyta przez ARP o adres MAC hosta 192.168.2.5 i wyśle ramkę bezpośrednio", correct: false, why: "ARP działa tylko w obrębie jednej sieci lokalnej. Host pyta o MAC bramy, nie odległego hosta."}
  - {text: "Odrzuci pakiet, bo adres jest w innej sieci", correct: false, why: "Od tego jest brama domyślna: przyjmuje wszystko, co nie należy do lokalnej podsieci."}
explanation: "192.168.2.5 nie mieści się w 192.168.1.0/24, więc pasuje tylko trasa domyślna. Docelowy adres IP w pakiecie się nie zmienia, zmienia się tylko adres MAC w ramce (na MAC bramy)."
:::

## Ćwiczenia w terminalu (na komputerze)
Na Linuksie, w WSL albo w terminalu w przeglądarce z zasobów modułu.

**a) Twoje interfejsy i adresy:**
```bash
ip -br addr
```
Każda linia to interfejs, jego stan i adresy z prefiksem. Zawsze jest `lo` z `127.0.0.1/8`.

**b) Tablica tras i trasa do konkretnego adresu:**
```bash
ip route
```
```bash
ip route get 1.1.1.1
```
Pierwsza komenda pokaże trasę `default via ...` i trasy lokalne. Druga powie, przez którą bramę i który interfejs
wyszedłby pakiet do `1.1.1.1`.

**c) Sąsiedzi w sieci lokalnej (tablica ARP):**
```bash
ip neigh
```
Zobaczysz adresy IP z Twojej podsieci i ich adresy MAC, zwykle co najmniej bramę.

**d) Podsieci w Pythonie:**
```bash
python3 -c 'import ipaddress; n = ipaddress.ip_network("10.0.0.0/22"); print(n.num_addresses, n[0], n[-1], n.netmask)'
```
Wypisze `1024 10.0.0.0 10.0.3.255 255.255.252.0`.
```bash
python3 -c 'import ipaddress; print(list(ipaddress.ip_network("10.0.0.0/24").subnets(new_prefix=26)))'
```
Cztery podsieci `/26`: zaczynają się od `.0`, `.64`, `.128` i `.192`.

**e) Czy dwa zakresy się nakładają:**
```bash
python3 -c 'import ipaddress as ip; print(ip.ip_network("10.0.1.0/24").overlaps(ip.ip_network("10.0.0.0/16")))'
```
Wypisze `True`: sieci `10.0.1.0/24` nie da się połączyć z `10.0.0.0/16` bez konfliktu adresów.

**f) Osiągalność i trasa:**
```bash
ping -c 3 127.0.0.1
```
```bash
ping -c 3 1.1.1.1
```
Trzy odpowiedzi z czasem w milisekundach i polem `ttl`. W niektórych środowiskach (kontenery, sieci firmowe)
`ping` na zewnątrz jest zablokowany. To nie musi oznaczać braku sieci, bo `ping` używa osobnego protokołu ICMP.

## Sprawdź się

:::cloze{id=wzor-podsieci}
text: "Podsieć z prefiksem /n ma 2 do potęgi ({{c1::32}} − n) adresów. Dla /26 to {{c2::64}} adresy, a dla /24 to {{c3::256}} adresów."
explanation: "Adres IPv4 ma 32 bity. Prefiks zabiera n bitów na sieć, reszta zostaje na hosty."
:::

:::quiz_single{id=co-64}
question: "Sieć `10.0.0.0/24` dzielisz na podsieci `/26`. Ile ich powstanie?"
options:
  - {text: "4", correct: true}
  - {text: "2", correct: false, why: "Dwie podsieci powstają przy /25. Każdy dodatkowy bit prefiksu podwaja liczbę podsieci."}
  - {text: "26", correct: false, why: "Liczba 26 to długość prefiksu w bitach, a nie liczba podsieci."}
  - {text: "64", correct: false, why: "64 to liczba adresów w jednej podsieci /26."}
explanation: "Dwa dodatkowe bity prefiksu (z 24 na 26) dają 2 do potęgi 2, czyli 4 podsieci po 64 adresy."
:::

:::quiz_single{id=nakladanie}
question: "Chcesz połączyć dwie sieci VPC (peering). Która para zakresów na to pozwala?"
options:
  - {text: "10.0.0.0/16 i 10.1.0.0/16", correct: true}
  - {text: "10.0.0.0/16 i 10.0.1.0/24", correct: false, why: "Druga sieć zawiera się w pierwszej, więc adresy są niejednoznaczne."}
  - {text: "192.168.0.0/16 i 192.168.5.0/24", correct: false, why: "192.168.5.0/24 jest częścią 192.168.0.0/16."}
explanation: "Sieci, które mają się ze sobą komunikować, muszą mieć rozłączne zakresy. Dlatego plan adresacji robi się na początku projektu."
:::

:::flashcard{id=zakresy-prywatne}
front: "Trzy prywatne zakresy IPv4 (RFC 1918) i adres loopback?"
back: "10.0.0.0/8, 172.16.0.0/12 (od 172.16 do 172.31) i 192.168.0.0/16. Loopback to 127.0.0.1 (cały zakres 127.0.0.0/8), w IPv6 ::1."
:::

:::flashcard{id=enkapsulacja}
front: "Co to enkapsulacja w sieci? Podaj przykład dla żądania HTTP."
back: "Każda warstwa pakuje dane warstwy wyższej i dokleja własny nagłówek. Żądanie HTTP jest w segmencie TCP (porty), ten w pakiecie IP (adresy IP), a ten w ramce Ethernet (adresy MAC)."
:::
