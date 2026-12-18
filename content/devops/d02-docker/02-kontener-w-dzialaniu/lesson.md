---
id: d02-docker.l02
title: "Kontener w działaniu: izolacja, dane, sieć, bezpieczeństwo"
estimated_minutes: 45
objectives:
  - "Wyjaśniam, że kontener to proces izolowany przez namespaces i ograniczany przez cgroups"
  - "Wiem, co robi docker stop i dlaczego PID 1 w kontenerze musi obsługiwać SIGTERM"
  - "Dobieram wolumen, bind mount albo tmpfs i rozumiem sieci bridge oraz publikowanie portów"
  - "Znam podstawowe praktyki bezpieczeństwa obrazów i kontenerów"
sources:
  - title: "Docker Docs: Resource constraints"
    url: "https://docs.docker.com/engine/containers/resource_constraints/"
    kind: docs
  - title: "Docker Docs: Volumes"
    url: "https://docs.docker.com/engine/storage/volumes/"
    kind: docs
  - title: "Docker Docs: Networking overview"
    url: "https://docs.docker.com/engine/network/"
    kind: docs
  - title: "Docker Docs: Docker Engine security"
    url: "https://docs.docker.com/engine/security/"
    kind: docs
  - title: "man 7 namespaces (Linux manual pages)"
    url: "https://man7.org/linux/man-pages/man7/namespaces.7.html"
    kind: docs
---
## Namespaces: co proces widzi
„Kontener” nie istnieje w jądrze Linuksa jako osobny byt. To **zwykły proces**, któremu jądro pokazuje
ograniczony widok systemu. Odpowiadają za to **przestrzenie nazw (namespaces)**. Każdy rodzaj izoluje jeden
zasób:

| Namespace | Co izoluje | Efekt w kontenerze |
|---|---|---|
| **pid** | numery procesów | aplikacja ma PID 1 i nie widzi procesów hosta |
| **net** | interfejsy, adresy IP, porty, routing | własny `eth0`, własny `localhost` |
| **mnt** | punkty montowania | własny system plików z obrazu |
| **uts** | nazwa hosta | własny `hostname` |
| **ipc** | pamięć współdzielona, kolejki | brak dostępu do IPC hosta |
| **user** | identyfikatory użytkowników | root w kontenerze może być zwykłym użytkownikiem na hoście |

Dwie rzeczy, które warto umieć powiedzieć na rozmowie:

- Z hosta proces kontenera widać normalnie, np. w `ps`, tylko pod **innym numerem PID**. Ten sam proces ma
  PID 1 w swoim namespace i np. 9473 na hoście.
- Docker domyślnie **nie włącza** user namespace. Root w kontenerze to wtedy ten sam UID 0 co root na hoście,
  ograniczony innymi mechanizmami. Dlatego uruchamianie aplikacji jako root w kontenerze jest ryzykiem.

Jądro jest wspólne: `uname -r` w kontenerze pokazuje wersję jądra hosta.

:::quiz_single{id=ns-pid}
question: "Uruchamiasz `docker run --rm alpine ps aux`. Ile procesów zobaczysz i dlaczego?"
options:
  - {text: "Jeden (`ps` z PID 1), bo kontener ma własny namespace pid i nie widzi procesów hosta", correct: true}
  - {text: "Wszystkie procesy hosta, bo kontener dzieli z nim jądro", correct: false, why: "Jądro jest wspólne, ale namespace pid ogranicza widok do procesów kontenera."}
  - {text: "Żadnego, bo `ps` nie działa w kontenerach", correct: false, why: "`ps` działa normalnie i pokaże sam siebie jako PID 1."}
:::

## Cgroups: ile proces może zużyć
Namespaces ograniczają to, co proces **widzi**. **Grupy kontrolne (cgroups)** ograniczają to, ile może
**zużyć**: pamięci, czasu procesora, operacji na dysku, liczby procesów.

```bash
docker run -d --memory=64m --cpus=0.5 alpine:3.22 sleep 300
```

- `--memory=64m`: twardy limit pamięci. Gdy procesy kontenera go przekroczą, jądro uruchamia **OOM killer**
  i zabija proces sygnałem SIGKILL. Kontener kończy się z kodem **137** (128 + 9), a `docker inspect` pokazuje
  `OOMKilled: true`.
- `--cpus=0.5`: kontener dostaje najwyżej połowę czasu jednego rdzenia. Przekroczenie nie zabija procesu,
  tylko go **spowalnia** (throttling).

Bez tych opcji kontener nie ma limitów i jeden wyciek pamięci może zagłodzić cały host.

Kody wyjścia warto znać na pamięć: **137** to SIGKILL (OOM albo `docker kill`, albo `docker stop` po upływie
czasu), **143** to SIGTERM (128 + 15), a **0** to poprawne zakończenie.

:::quiz_single{id=oom-137}
question: "Kontener z limitem `--memory=256m` kończy się z kodem 137, a `docker inspect` pokazuje `OOMKilled: true`. Co się stało?"
options:
  - {text: "Procesy kontenera przekroczyły limit pamięci cgroup i jądro zabiło proces sygnałem SIGKILL", correct: true}
  - {text: "Aplikacja rzuciła wyjątek `MemoryError` i zakończyła się sama", correct: false, why: "Własne zakończenie dałoby inny kod (np. 1) i `OOMKilled: false`. Kod 137 to 128 + 9, czyli SIGKILL."}
  - {text: "Na hoście skończyło się miejsce na dysku", correct: false, why: "OOM dotyczy pamięci RAM, a nie dysku."}
:::

## PID 1, sygnały i docker stop
`docker stop` wysyła do **PID 1 kontenera** sygnał SIGTERM, czeka domyślnie **10 sekund**, a potem wysyła
SIGKILL. Poprawna aplikacja po SIGTERM kończy obsługę bieżących żądań, zamyka połączenia i wychodzi.

PID 1 jest w Linuksie traktowany wyjątkowo: jądro **nie stosuje dla niego domyślnej reakcji na sygnał**.
Zwykły proces bez własnej obsługi SIGTERM po prostu się kończy. Proces z PID 1 bez własnej obsługi SIGTERM
**ignoruje** ten sygnał. Skutek: `docker stop` wisi 10 sekund, a potem kontener ginie od SIGKILL z kodem 137,
bez sprzątania.

Trzy sposoby, żeby było dobrze:

1. Aplikacja sama obsługuje SIGTERM (robią to serwery produkcyjne, np. gunicorn i uvicorn).
2. `docker run --init`: Docker wstawia jako PID 1 mały program init, który przekazuje sygnały aplikacji
   i sprząta procesy zombie.
3. Forma exec w `CMD`. W formie shell PID 1 ma `/bin/sh`, które nie przekazuje sygnału dalej.

Ten sam mechanizm działa w Kubernetesie: przy usuwaniu Poda kontener dostaje SIGTERM, a po czasie
`terminationGracePeriodSeconds` (domyślnie 30 s) SIGKILL.

:::quiz_single{id=stop-10s}
question: "`docker stop web` trwa zawsze dokładnie 10 sekund, a kontener kończy się z kodem 137. Jaka jest najbardziej prawdopodobna przyczyna?"
options:
  - {text: "Proces z PID 1 nie reaguje na SIGTERM, więc po 10 sekundach Docker wysyła SIGKILL", correct: true}
  - {text: "Kontener przekroczył limit pamięci", correct: false, why: "OOM też daje 137, ale nie ma związku z komendą `docker stop` ani ze stałym czasem 10 sekund."}
  - {text: "Docker zawsze czeka 10 sekund przed zatrzymaniem", correct: false, why: "10 sekund to maksymalny czas oczekiwania. Jeśli proces wyjdzie po SIGTERM, `docker stop` kończy się od razu."}
explanation: "Poprawnie zatrzymany kontener kończy się zwykle kodem 0 (aplikacja posprzątała i wyszła) albo 143 (zakończona przez SIGTERM)."
:::

## Dane: wolumeny, bind mounty, tmpfs
Warstwa zapisywalna kontenera znika przy `docker rm`. Baza danych w kontenerze bez dodatkowej konfiguracji
traci więc dane przy każdej wymianie kontenera. Są trzy sposoby podłączenia trwałego lub zewnętrznego miejsca:

| Rodzaj | Zapis | Gdzie leżą dane | Do czego |
|---|---|---|---|
| **Wolumen (volume)** | `-v dane:/var/lib/postgresql` | w katalogu zarządzanym przez Dockera | dane aplikacji i baz na jednym hoście |
| **Bind mount** | `-v "$(pwd)":/app` | w dowolnym katalogu hosta | kod podczas developmentu, pliki konfiguracyjne |
| **tmpfs** | `--tmpfs /tmp` | w pamięci RAM | pliki tymczasowe, które nie mogą trafić na dysk |

Wolumen nazwany żyje niezależnie od kontenerów: `docker rm` go nie usuwa, trzeba zrobić `docker volume rm`.
Bind mount wiąże kontener z układem katalogów konkretnej maszyny i daje mu dostęp do plików hosta, dlatego
na produkcji wybiera się wolumeny.

Dłuższy zapis `--mount type=bind,source=...,target=...,readonly` robi to samo co `-v`, ale jest czytelniejszy
i pozwala jawnie zamontować katalog tylko do odczytu.

:::quiz_single{id=dane-bazy}
question: "Uruchamiasz PostgreSQL w kontenerze bez żadnego wolumenu. Po `docker rm -f db` i ponownym `docker run` baza jest pusta. Dlaczego?"
options:
  - {text: "Dane były w warstwie zapisywalnej starego kontenera, która została usunięta razem z nim", correct: true}
  - {text: "PostgreSQL czyści dane przy każdym starcie", correct: false, why: "Po zwykłym `docker stop` i `docker start` tego samego kontenera dane by zostały; znikają, bo powstał nowy kontener."}
  - {text: "Obraz został pobrany na nowo z rejestru", correct: false, why: "Obraz jest ten sam i nie zawiera Twoich danych; dane nigdy nie trafiają do obrazu."}
:::

## Sieci: bridge, DNS i publikowanie portów
Każdy kontener ma własny namespace sieciowy, więc `localhost` w kontenerze to **sam kontener**, a nie host.

- **Domyślna sieć `bridge`:** kontenery dostają adresy IP i mogą się łączyć po IP, ale **nie po nazwie**.
- **Własna sieć typu bridge** (`docker network create moja`): kontenery w tej samej sieci znajdują się
  **po nazwie kontenera**, bo Docker uruchamia dla niej wewnętrzny DNS. Kontenery spoza sieci nie mają do
  nich dostępu. To zalecany sposób łączenia kontenerów.
- **`--network host`:** kontener używa sieci hosta bez izolacji. **`--network none`:** tylko `lo`, bez sieci.

**Publikowanie portu** `-p 8000:80` znaczy „port 8000 hosta przekieruj na port 80 kontenera” (kolejność:
host, potem kontener). Domyślnie Docker nasłuchuje na wszystkich interfejsach hosta (`0.0.0.0`). Jeśli port ma
być dostępny tylko lokalnie, podaj adres: `-p 127.0.0.1:8000:80`.

Kontenery w tej samej sieci rozmawiają **bezpośrednio po portach kontenera** i nie potrzebują do tego `-p`.
Publikacja jest tylko dla ruchu spoza Dockera.

:::quiz_single{id=siec-nazwa}
question: "Kontenery `api` i `db` uruchomiono bez opcji `--network`. `api` nie może połączyć się z hostem o nazwie `db`. Dlaczego?"
options:
  - {text: "W domyślnej sieci bridge nie działa rozwiązywanie nazw kontenerów; trzeba użyć własnej sieci", correct: true}
  - {text: "Brakuje opcji `-p 5432:5432` przy `db`", correct: false, why: "Publikacja portu jest dla ruchu z hosta i z zewnątrz. Kontenery w jednej sieci łączą się bezpośrednio."}
  - {text: "Kontenery nigdy nie mogą się łączyć bez `--network host`", correct: false, why: "Mogą: wystarczy wspólna sieć utworzona przez `docker network create`."}
:::

:::cloze{id=port-kolejnosc}
text: "W opcji -p 8080:80 liczba 8080 to port {{c1::hosta}}, a 80 to port {{c2::kontenera}}."
accept:
  c1: ["hosta", "host", "na hoście", "komputera"]
  c2: ["kontenera", "kontener", "w kontenerze"]
explanation: "Ta sama kolejność (host, potem kontener) obowiązuje w wolumenach: `-v katalog_hosta:katalog_w_kontenerze`."
:::

## Bezpieczeństwo: dobre praktyki
Kontener zmniejsza skutki włamania, ale nie jest sejfem. Jądro jest wspólne, a domyślny użytkownik to root.

1. **Nie uruchamiaj aplikacji jako root.** Dodaj w Dockerfile użytkownika i instrukcję `USER`:
   ```dockerfile
   RUN useradd --create-home --uid 10001 appuser
   USER appuser
   ```
2. **Mały, przypięty obraz bazowy.** Mniej pakietów to mniej podatności. Używaj konkretnego tagu
   (`python:3.14-slim`), a nie `latest`.
3. **Żadnych sekretów w obrazie.** Wszystko, co przeszło przez `ENV`, `ARG` albo `COPY`, zostaje w warstwach
   i metadanych; każdy, kto ma obraz, odczyta to przez `docker history`. Sekrety podaje się przy starcie
   (zmienne, pliki sekretów), a na czas budowania przez `RUN --mount=type=secret`.
4. **Ogranicz uprawnienia przy starcie:** `--read-only` (system plików tylko do odczytu), `--cap-drop ALL`
   (zabiera rootowi w kontenerze specjalne uprawnienia jądra, tzw. capabilities),
   `--security-opt no-new-privileges`.
5. **Ustaw limity** pamięci i CPU.
6. **Nie montuj `/var/run/docker.sock`** do kontenera bez potrzeby i nie używaj `--privileged`. Dostęp do
   gniazda Dockera to w praktyce uprawnienia roota na hoście.
7. **Skanuj obrazy** pod kątem znanych podatności (np. Trivy albo Docker Scout) i regularnie je przebudowuj,
   żeby dostać poprawki z obrazu bazowego.

:::quiz_single{id=sekret-arg}
question: "Ktoś przekazał token przez `--build-arg API_TOKEN=...` i w Dockerfile użył go w `RUN`. Na końcu dodał `RUN unset API_TOKEN`. Czy token jest bezpieczny?"
options:
  - {text: "Nie. Wartość argumentu jest zapisana w historii obrazu i pokaże ją `docker history --no-trunc`", correct: true}
  - {text: "Tak, bo `unset` usuwa zmienną z obrazu", correct: false, why: "`unset` działa tylko w powłoce tej jednej instrukcji RUN i niczego nie zmienia w zapisanych metadanych."}
  - {text: "Tak, bo argumenty budowania nigdy nie trafiają do obrazu", correct: false, why: "Nie trafiają do zmiennych środowiskowych kontenera, ale są widoczne w historii warstw, które ich użyły."}
explanation: "Do sekretów w czasie budowania służy `RUN --mount=type=secret,id=...`: plik jest widoczny tylko w trakcie tej instrukcji i nie trafia do warstwy."
:::

## Ćwiczenia w terminalu (na komputerze): izolacja i limity
Używamy obrazów `lab:2` z poprzedniej lekcji, `alpine:3.22` i `python:3.14-slim`.

**a) Namespaces od środka:**
```bash
docker run --rm alpine:3.22 ps aux
```
Jeden proces: `ps aux` z PID 1.
```bash
docker run --rm alpine:3.22 hostname
```
Nazwa hosta to losowy identyfikator kontenera, a nie nazwa Twojego komputera.
```bash
docker run --rm alpine:3.22 uname -r
```
Wersja jądra jest taka jak z `uname -r` na hoście (w Docker Desktop: jądro jego maszyny wirtualnej).

**b) Ten sam proces widziany z hosta:**
```bash
docker run -d --name ns1 alpine:3.22 sleep 300
```
```bash
docker top ns1
```
Kolumna `PID` pokazuje numer procesu `sleep 300` **na hoście** (duża liczba), choć w kontenerze to PID 1.
Kolumna `UID` to `root`. Na natywnym Linuksie możesz jeszcze obejrzeć namespaces tego procesu:
```bash
sudo ls -l /proc/$(docker inspect ns1 --format '{{.State.Pid}}')/ns
```
Zobaczysz dowiązania `pid`, `net`, `mnt`, `uts`, `ipc` z numerami innymi niż w `ls -l /proc/$$/ns`.
```bash
docker rm -f ns1
```

**c) Limity cgroups:**
```bash
docker run -d --name lim --memory=64m --cpus=0.5 alpine:3.22 sleep 300
```
```bash
docker stats --no-stream lim
```
Kolumna `MEM USAGE / LIMIT` pokazuje limit `64MiB` zamiast całej pamięci hosta.
```bash
docker exec lim sh -c 'cat /sys/fs/cgroup/memory.max 2>/dev/null || cat /sys/fs/cgroup/memory/memory.limit_in_bytes'
```
Wypisze `67108864`, czyli 64 MiB w bajtach. Pierwsza ścieżka jest dla cgroup v2, druga dla starszej v1.
```bash
docker rm -f lim
```

**d) OOM kill:**
```bash
docker run --name oom --memory=64m python:3.14-slim python -c "x = bytearray(500 * 1024 * 1024)"
```
```bash
docker inspect oom --format 'oom={{.State.OOMKilled}} code={{.State.ExitCode}}'
```
Wypisze `oom=true code=137`: proces chciał 500 MB przy limicie 64 MB.
```bash
docker rm oom
```

**e) PID 1 i SIGTERM:**
```bash
docker run -d --name web lab:2
```
```bash
time docker stop web
```
Trwa około 10 sekund: serwer deweloperski Flaska jako PID 1 nie obsłużył SIGTERM.
```bash
docker inspect web --format '{{.State.ExitCode}}'
```
Wypisze `137`. Teraz to samo z `--init`:
```bash
docker rm web && docker run -d --init --name web lab:2
```
```bash
time docker stop web
```
Trwa ułamek sekundy, a kod wyjścia to `143`: init przekazał SIGTERM do aplikacji, która nie jest już PID 1.
```bash
docker rm web
```

## Ćwiczenia w terminalu (na komputerze): dane, sieci, użytkownik
Dalej używamy tych samych obrazów co w poprzednim kroku.

**f) Wolumen przeżywa kontenery:**
```bash
docker volume create dane
```
```bash
docker run --rm -v dane:/data alpine:3.22 sh -c 'echo "zapisane w wolumenie" > /data/plik.txt'
```
```bash
docker run --rm -v dane:/data alpine:3.22 cat /data/plik.txt
```
Drugi, zupełnie nowy kontener wypisze `zapisane w wolumenie`. Dla porównania bez wolumenu:
```bash
docker run --name tmp1 alpine:3.22 sh -c 'echo "tylko w kontenerze" > /plik.txt' && docker rm tmp1
```
```bash
docker run --rm alpine:3.22 cat /plik.txt
```
Błąd `No such file or directory`: plik był w warstwie usuniętego kontenera.
```bash
docker volume rm dane
```

**g) Bind mount tylko do odczytu:**
```bash
echo "z hosta" > host.txt
```
```bash
docker run --rm -v "$(pwd)":/work alpine:3.22 cat /work/host.txt
```
Wypisze `z hosta`.
```bash
docker run --rm --mount type=bind,source="$(pwd)",target=/work,readonly alpine:3.22 sh -c 'echo x > /work/y'
```
Błąd `Read-only file system`.

**h) DNS we własnej sieci:**
```bash
docker network create siec-lab
```
```bash
docker run -d --name api --network siec-lab lab:2
```
```bash
docker run --rm --network siec-lab alpine:3.22 wget -qO- http://api:8000
```
Wypisze `Czesc, wersja 2!`: nazwa `api` została rozwiązana, a port nie był publikowany przez `-p`.
```bash
docker run --rm alpine:3.22 wget -qO- -T 3 http://api:8000
```
Błąd `bad address 'api:8000'`: ten kontener jest w domyślnej sieci i nie zna nazwy `api`.
```bash
docker rm -f api && docker network rm siec-lab
```

**i) Użytkownik bez uprawnień roota:** w `docker-lab` dopisz do Dockerfile przed `EXPOSE` dwie linie z punktu 1
kroku o bezpieczeństwie, a potem:
```bash
docker build -t lab:3 . && docker run -d --name web lab:3
```
```bash
docker exec web id
```
Wypisze `uid=10001(appuser) gid=10001(appuser) groups=10001(appuser)`.
```bash
docker exec web touch /app/x
```
Błąd `Permission denied`: katalog `/app` należy do roota, więc aplikacja nie może podmienić własnego kodu.
```bash
docker rm -f web
```

**j) Sekret w historii obrazu:** utwórz `Dockerfile.sec`:
```dockerfile
FROM alpine:3.22
ARG API_TOKEN
RUN echo "uzywam tokenu" > /log.txt
```
```bash
docker build -f Dockerfile.sec --build-arg API_TOKEN=supertajne123 -t sec:1 .
```
```bash
docker history --no-trunc sec:1
```
W wierszu instrukcji `RUN` widać `API_TOKEN=supertajne123`.

## Sprawdź się

:::match{id=ns-cgroups}
question: "Dopasuj mechanizm jądra do efektu"
pairs:
  - {left: "namespace pid", right: "aplikacja ma PID 1 i nie widzi procesów hosta"}
  - {left: "namespace net", right: "kontener ma własny localhost i własne porty"}
  - {left: "namespace mnt", right: "kontener widzi system plików z obrazu"}
  - {left: "cgroups", right: "kontener nie zużyje więcej pamięci niż limit"}
explanation: "Skrót na rozmowę: namespaces decydują, co proces widzi, a cgroups, ile może zużyć."
:::

:::quiz_single{id=localhost}
question: "Aplikacja w kontenerze łączy się z bazą pod adresem `localhost:5432`. Baza działa w **innym** kontenerze. Co się stanie?"
options:
  - {text: "Połączenie się nie uda, bo `localhost` w kontenerze to sam ten kontener", correct: true}
  - {text: "Zadziała, bo wszystkie kontenery dzielą `localhost` hosta", correct: false, why: "Każdy kontener ma własny namespace sieciowy z własnym interfejsem `lo`."}
  - {text: "Zadziała, jeśli baza ma opublikowany port przez `-p 5432:5432`", correct: false, why: "Publikacja otwiera port na hoście. `localhost` w kontenerze aplikacji nadal wskazuje na nią samą."}
explanation: "Poprawnie: oba kontenery w jednej własnej sieci i adres `db:5432`, gdzie `db` to nazwa kontenera z bazą."
:::

:::quiz_multi{id=bezpieczenstwo}
question: "Które praktyki realnie zmniejszają ryzyko? Zaznacz wszystkie poprawne."
options:
  - {text: "Instrukcja `USER` z użytkownikiem innym niż root", correct: true}
  - {text: "Przypięta wersja małego obrazu bazowego", correct: true}
  - {text: "Uruchamianie z `--cap-drop ALL` i `--read-only`, jeśli aplikacja na to pozwala", correct: true}
  - {text: "Przekazanie hasła do bazy przez `ENV` w Dockerfile", correct: false, why: "Wartość zostaje w obrazie i widzi ją każdy, kto może go pobrać."}
  - {text: "Zamontowanie `/var/run/docker.sock`, żeby aplikacja mogła sama się restartować", correct: false, why: "Dostęp do gniazda Dockera pozwala uruchomić dowolny kontener z dostępem do hosta, czyli daje uprawnienia roota."}
:::

:::true_false{id=root-w-kontenerze}
statement: "Przy domyślnej konfiguracji Dockera proces działający jako root w kontenerze ma na hoście UID zwykłego, nieuprzywilejowanego użytkownika."
answer: false
why: "Domyślnie user namespace nie jest używany, więc root w kontenerze to UID 0 także z punktu widzenia hosta. Ograniczają go capabilities, seccomp i pozostałe namespaces. Mapowanie na zwykłego użytkownika daje dopiero tryb rootless albo `userns-remap`."
:::

:::quiz_single{id=p-interfejs}
question: "Na serwerze z publicznym adresem IP uruchamiasz `docker run -d -p 5432:5432 postgres:18`. Kto może się połączyć z portem 5432?"
options:
  - {text: "Każdy, kto ma sieciowy dostęp do serwera, bo domyślnie port jest publikowany na wszystkich interfejsach (`0.0.0.0`)", correct: true}
  - {text: "Tylko procesy na tym serwerze, bo Docker domyślnie publikuje na `127.0.0.1`", correct: false, why: "Tak będzie dopiero po jawnym `-p 127.0.0.1:5432:5432`."}
  - {text: "Tylko inne kontenery", correct: false, why: "Inne kontenery w tej samej sieci nie potrzebują `-p` wcale; publikacja jest właśnie dla ruchu z zewnątrz."}
:::

:::flashcard{id=fiszka-kontener}
front: "Czym pod spodem jest kontener w Linuksie?"
back: "Zwykłym procesem (lub grupą procesów) na jądrze hosta, który: widzi ograniczony fragment systemu dzięki namespaces (pid, net, mnt, uts, ipc, user), ma limity zasobów z cgroups i system plików złożony z warstw obrazu plus warstwy zapisywalnej."
:::

:::flashcard{id=fiszka-stop}
front: "Co robi `docker stop` i co znaczą kody 137 i 143?"
back: "Wysyła SIGTERM do PID 1 kontenera, czeka domyślnie 10 s, potem wysyła SIGKILL. 143 = 128 + 15: proces zakończony przez SIGTERM. 137 = 128 + 9: zabity przez SIGKILL (po upływie czasu albo przez OOM killer). PID 1 bez własnej obsługi SIGTERM ignoruje ten sygnał."
:::
