---
id: c03-systemd-logi.l01
title: "systemd: unity, systemctl i cele"
estimated_minutes: 40
objectives:
  - "Wiem, czym jest unit i czytam plik usługi (sekcje Unit, Service, Install)"
  - "Odróżniam start od enable i wiem, kiedy potrzebny jest daemon-reload"
  - "Rozumiem różnicę między zależnością (Wants, Requires) a kolejnością (After)"
  - "Wiem, czym są cele (targets) i jak sprawdzić, dlaczego usługa nie działa"
sources:
  - title: "Dokumentacja systemd: systemd.unit"
    url: "https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html"
    kind: docs
  - title: "Dokumentacja systemd: systemd.service"
    url: "https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html"
    kind: docs
  - title: "Dokumentacja systemd: systemctl"
    url: "https://www.freedesktop.org/software/systemd/man/latest/systemctl.html"
    kind: docs
---
## Po co jest systemd
Z modułu o procesach wiesz, że **PID 1** to pierwszy proces po starcie systemu. W większości dystrybucji
(Ubuntu, Debian, Fedora, RHEL) jest nim **systemd**. Jego główne zadania:

- uruchamia usługi przy starcie systemu, we właściwej kolejności,
- **pilnuje** ich: wie, czy działają, i potrafi je zrestartować po awarii,
- zbiera ich logi (robi to `journald`, część systemd),
- zamyka je porządnie przy wyłączaniu systemu.

Wszystko, czym systemd zarządza, nazywa się **unit** (jednostka). Rodzaj unitu poznasz po końcówce nazwy:

| Końcówka | Co to jest |
|---|---|
| `.service` | usługa, czyli proces lub grupa procesów (np. `nginx.service`) |
| `.timer` | harmonogram, który uruchamia inną jednostkę (zamiennik crona) |
| `.target` | cel: nazwana grupa unitów, np. „system gotowy dla wielu użytkowników” |
| `.socket` | gniazdo; systemd nasłuchuje i uruchamia usługę przy pierwszym połączeniu |
| `.mount` | punkt montowania systemu plików |

Dlaczego to ważne w pracy: prawie każda usługa na serwerze z Linuksem (baza, serwer WWW, agent monitoringu,
Docker) jest unitem. Pytanie „usługa nie działa, co robisz?” zaczyna się od `systemctl status` i `journalctl`.

:::match{id=typy-unitow}
question: "Dopasuj końcówkę unitu do opisu"
pairs:
  - {left: ".service", right: "proces usługi uruchamiany i pilnowany przez systemd"}
  - {left: ".timer", right: "uruchamia inną jednostkę o zadanym czasie"}
  - {left: ".target", right: "nazwana grupa unitów, punkt synchronizacji przy starcie"}
  - {left: ".socket", right: "gniazdo, na którym systemd nasłuchuje w imieniu usługi"}
explanation: "Typ unitu wynika z końcówki nazwy pliku. Najczęściej będziesz pisać pliki .service i .timer."
:::

## Plik usługi: trzy sekcje
Unit to zwykły plik tekstowy. Przykład prostej usługi:

```ini
[Unit]
Description=Moja aplikacja
After=network.target

[Service]
User=app
WorkingDirectory=/srv/app
ExecStart=/usr/bin/python3 -m http.server 8099
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

- **`[Unit]`**: opis i relacje z innymi unitami (tu: startuj po `network.target`).
- **`[Service]`**: jak uruchomić proces. `ExecStart` to komenda, `User` to użytkownik, na którym proces działa
  (bez tej linii usługa systemowa działa jako root), `Restart` to polityka restartu (druga lekcja).
- **`[Install]`**: co ma się stać przy `systemctl enable`. `WantedBy=multi-user.target` znaczy: „włączaj mnie
  przy zwykłym starcie systemu”.

Dwie pułapki w `ExecStart`:

1. Pierwsze słowo powinno być **pełną ścieżką** do programu (`/usr/bin/python3`, nie `python3`). Dokumentacja
   dopuszcza też samą nazwę pliku, ale wtedy systemd szuka jej na własnej, stałej liście katalogów, a nie w Twoim `PATH`.
2. To **nie jest shell**. Potok `|`, przekierowanie `>` i `&&` nie działają. Jeśli ich potrzebujesz, uruchom
   shell jawnie: `ExecStart=/bin/sh -c 'komenda | druga'`.

Pole `Type=` mówi, po czym systemd poznaje, że usługa wystartowała. Domyślne `simple` uznaje usługę za
uruchomioną od razu po utworzeniu procesu. `oneshot` jest dla skryptów, które robią coś i się kończą.
`notify` czeka, aż program sam zgłosi gotowość.

:::quiz_single{id=execstart-potok}
question: "W pliku usługi jest linia `ExecStart=/usr/bin/backup.sh | gzip > /tmp/b.gz`. Co się stanie?"
options:
  - {text: "Znaki `|` i `>` nie zadziałają jak w shellu, bo systemd nie uruchamia komendy przez shell", correct: true}
  - {text: "Zadziała normalnie, bo systemd uruchamia każdą komendę przez bash", correct: false, why: "systemd sam rozbija linię na argumenty i wywołuje program bezpośrednio. Shell trzeba wywołać jawnie."}
  - {text: "Zadziała, ale tylko gdy usługa działa jako root", correct: false, why: "Użytkownik nie ma tu znaczenia. Problemem jest brak shella, który rozumie potoki."}
explanation: "Dokumentacja systemd.service mówi wprost, że składnia shella (potoki, przekierowania) nie jest obsługiwana. Rozwiązanie: `ExecStart=/bin/sh -c '...'` albo osobny skrypt."
:::

:::true_false{id=user-root}
statement: "Usługa systemowa bez linii `User=` w sekcji [Service] działa domyślnie jako root."
answer: true
why: "Menedżer systemowy działa jako root i tak uruchamia usługi, jeśli nie podasz innego użytkownika. Dlatego dla własnych aplikacji ustawia się `User=` na konto bez uprawnień administratora."
:::

## Gdzie leżą unity i jak je zmieniać
Pliki unitów systemowych leżą w kilku katalogach. Najważniejsze, od najwyższego priorytetu:

1. `/etc/systemd/system/`: Twoje pliki i zmiany administratora.
2. `/run/systemd/system/`: pliki tymczasowe, znikają po restarcie.
3. `/usr/lib/systemd/system/`: pliki dostarczone przez pakiety (np. przez `apt install nginx`).

Jeśli plik o tej samej nazwie jest w dwóch miejscach, wygrywa ten z katalogu wyżej na liście.

**Nie edytuj plików w `/usr/lib`**: aktualizacja pakietu je nadpisze. Zamiast tego użyj:

```bash
sudo systemctl edit nginx
```

Ta komenda tworzy plik `/etc/systemd/system/nginx.service.d/override.conf` (tak zwany **drop-in**). Wpisujesz
w nim tylko te linie, które chcesz zmienić, a reszta zostaje z oryginału. Cały wynik po złożeniu pokaże
`systemctl cat nginx`.

systemd trzyma konfigurację unitów w pamięci. Po **ręcznej** zmianie pliku na dysku musisz mu kazać wczytać ją ponownie:

```bash
sudo systemctl daemon-reload
```

Bez tego `systemctl restart` uruchomi usługę ze starą konfiguracją (a `systemctl status` wypisze ostrzeżenie,
że plik na dysku się zmienił). `daemon-reload` nie restartuje usług, tylko wczytuje pliki.

:::quiz_single{id=daemon-reload}
question: "Zmieniłeś ręcznie `ExecStart` w `/etc/systemd/system/app.service` i zrobiłeś `systemctl restart app`. Usługa dalej startuje ze starą komendą. Czego zabrakło?"
options:
  - {text: "`systemctl daemon-reload` przed restartem", correct: true}
  - {text: "`systemctl enable app`", correct: false, why: "enable dotyczy tylko uruchamiania przy starcie systemu, nie wczytuje zmian w pliku."}
  - {text: "Restartu całego serwera, bo systemd czyta pliki tylko przy starcie", correct: false, why: "Restart by pomógł, ale nie jest potrzebny. Do ponownego wczytania plików służy daemon-reload."}
explanation: "systemd pracuje na wersji unitu wczytanej do pamięci. Kolejność po ręcznej edycji: daemon-reload, potem restart usługi."
:::

:::quiz_single{id=drop-in}
question: "Chcesz dodać zmienną środowiskową do usługi `nginx` zainstalowanej z pakietu. Jak zrobić to poprawnie?"
options:
  - {text: "`systemctl edit nginx`, czyli drop-in w `/etc/systemd/system/nginx.service.d/`", correct: true}
  - {text: "Edytować `/usr/lib/systemd/system/nginx.service`", correct: false, why: "Ten plik należy do pakietu. Aktualizacja go nadpisze i zmiana zniknie."}
  - {text: "Dopisać `export` do `/root/.bashrc`", correct: false, why: "Usługi systemd nie czytają plików startowych shella. Środowisko usługi ustawia się przez `Environment=` lub `EnvironmentFile=`."}
explanation: "Drop-in nadpisuje tylko wybrane ustawienia i przetrwa aktualizację pakietu."
:::

## systemctl na co dzień

| Komenda | Co robi |
|---|---|
| `systemctl status nginx` | stan, PID, ostatnie linie logu |
| `systemctl start / stop / restart nginx` | uruchom, zatrzymaj, uruchom ponownie **teraz** |
| `systemctl reload nginx` | przeładuj konfigurację bez zatrzymywania (jeśli usługa to umie) |
| `systemctl enable / disable nginx` | włącz lub wyłącz uruchamianie **przy starcie systemu** |
| `systemctl enable --now nginx` | enable i start jednocześnie |
| `systemctl is-active nginx`, `is-enabled nginx` | krótka odpowiedź, wygodna w skryptach |
| `systemctl --failed` | lista unitów, które zakończyły się błędem |
| `systemctl list-units --type=service` | załadowane usługi |

Najczęstszy błąd początkujących: **`start` i `enable` to dwie niezależne rzeczy.**

- `start` uruchamia usługę teraz, ale po restarcie serwera usługa nie wstanie.
- `enable` tworzy dowiązanie symboliczne (symlink) w katalogu celu z sekcji `[Install]`, np.
  `/etc/systemd/system/multi-user.target.wants/`. Usługa wstanie przy następnym starcie systemu, ale **teraz** nie jest uruchamiana.

Jak czytać `systemctl status`:

- `Loaded: loaded (...; enabled; ...)`: plik wczytany, a `enabled` lub `disabled` mówi o starcie przy boocie.
- `Active: active (running)`: działa. `inactive (dead)`: zatrzymana. `failed`: zakończyła się błędem.
- Na dole jest kilka ostatnich linii logu. Pełne logi pokaże `journalctl -u nginx`.

:::quiz_single{id=start-enable}
question: "Zrobiłeś `systemctl start app`. Aplikacja działa. W nocy serwer się zrestartował i rano aplikacja nie działa. Najbardziej prawdopodobna przyczyna?"
options:
  - {text: "Usługa nie była włączona przez `systemctl enable`, więc nie startuje przy boocie", correct: true}
  - {text: "Zabrakło `daemon-reload`", correct: false, why: "Po restarcie systemu systemd i tak czyta wszystkie pliki od nowa."}
  - {text: "`start` działa tylko do wylogowania użytkownika", correct: false, why: "Usługa systemowa nie jest związana z Twoją sesją. Działała do restartu systemu."}
explanation: "start dotyczy chwili obecnej, enable dotyczy startu systemu. `systemctl enable --now app` robi jedno i drugie."
:::

:::cloze{id=is-enabled}
text: "Stan „usługa wstanie przy starcie systemu” sprawdzisz komendą systemctl {{c1::is-enabled}} nginx, a stan „usługa działa teraz” komendą systemctl {{c2::is-active}} nginx."
explanation: "Obie komendy wypisują jedno słowo i ustawiają kod wyjścia, więc dobrze nadają się do skryptów."
:::

## Zależności, kolejność i cele (targets)
W sekcji `[Unit]` są dwa **różne** rodzaje relacji i często się je myli:

- **Zależność**: „gdy startujesz mnie, wystartuj też tamto”.
  - `Wants=b.service`: słaba. Jeśli `b` nie wstanie, ja i tak startuję.
  - `Requires=b.service`: mocna. Jeśli `b` nie uda się uruchomić (a jest też `After=b.service`), ja nie startuję. Gdy `b` zostanie zatrzymana, ja też.
- **Kolejność**: `After=b.service` i `Before=b.service`. Mówią tylko, **kto pierwszy**, jeśli oba unity i tak startują.

Sama `Requires=` nie ustala kolejności: bez `After=` oba unity startują równolegle. Dlatego zwykle pisze się
obie linie razem, np. `Requires=postgresql.service` i `After=postgresql.service`.

**Cel (target)** to unit, który sam nic nie uruchamia, tylko grupuje inne. Najważniejsze:

- `multi-user.target`: normalny tryb serwera (sieć, usługi, logowanie w konsoli).
- `graphical.target`: to samo plus środowisko graficzne.
- `default.target`: dowiązanie do celu, do którego system startuje. Sprawdzisz je przez `systemctl get-default`.

`WantedBy=multi-user.target` w sekcji `[Install]` znaczy więc: „po `enable` dopisz mnie do listy rzeczy,
których chce `multi-user.target`”.

:::quiz_single{id=requires-after}
question: "Unit aplikacji ma `Requires=postgresql.service`, ale nie ma `After=`. Co się dzieje przy starcie systemu?"
options:
  - {text: "Obie usługi są uruchamiane, ale równolegle, więc aplikacja może wystartować, zanim baza będzie gotowa", correct: true}
  - {text: "Aplikacja zawsze czeka na pełny start bazy", correct: false, why: "Kolejność ustala dopiero `After=`. `Requires=` mówi tylko, że baza ma zostać uruchomiona razem z aplikacją."}
  - {text: "systemd zgłasza błąd składni i nie wczytuje unitu", correct: false, why: "To poprawny unit. Zależność bez kolejności jest dozwolona."}
explanation: "Zależność (Wants, Requires) i kolejność (After, Before) to niezależne mechanizmy. Zwykle potrzebujesz obu naraz."
:::

:::quiz_multi{id=wants-requires}
question: "Które zdania o `Wants=` i `Requires=` są prawdziwe?"
options:
  - {text: "`Wants=` pozwala unitowi wystartować, nawet gdy wskazana usługa nie wstała", correct: true}
  - {text: "Zatrzymanie usługi wskazanej w `Requires=` zatrzymuje też unit, który jej wymaga", correct: true}
  - {text: "`Requires=` gwarantuje, że wskazana usługa wystartuje wcześniej", correct: false, why: "Kolejność daje tylko `After=` lub `Before=`."}
  - {text: "`Wants=` i `WantedBy=` wpisuje się w tej samej sekcji", correct: false, why: "`Wants=` jest w sekcji [Unit], a `WantedBy=` w sekcji [Install] i działa dopiero po `systemctl enable`."}
explanation: "Dokumentacja zaleca `Wants=` jako domyślny wybór, bo system jest wtedy odporniejszy na awarię pojedynczej usługi."
:::

## Ćwiczenia w terminalu (na komputerze)
Potrzebujesz Linuksa z systemd i uprawnieniami roota: własnego Ubuntu, WSL2 z włączonym systemd albo darmowego
terminala w przeglądarce z zasobów modułu (iximiuz Labs lub Killercoda). W zwykłym kontenerze Dockera systemd
zwykle nie działa.

**a) Czy PID 1 to systemd i do jakiego celu startuje system:**
```bash
ps -p 1 -o comm=
```
```bash
systemctl get-default
```
Pierwsza komenda wypisze `systemd`, druga najczęściej `multi-user.target` albo `graphical.target`.

**b) Obejrzyj istniejącą usługę:**
```bash
systemctl status ssh
```
```bash
systemctl cat ssh
```
`status` pokaże linie `Loaded` i `Active`, a `cat` treść pliku unitu razem ze ścieżką. Jeśli nie ma `ssh`, weź `cron`.

**c) Napisz własną usługę.** Utwórz plik `/etc/systemd/system/hello.service`:
```bash
sudo tee /etc/systemd/system/hello.service > /dev/null <<'EOF'
[Unit]
Description=Prosty serwer HTTP (cwiczenie)
After=network.target

[Service]
ExecStart=/usr/bin/python3 -m http.server 8099
WorkingDirectory=/tmp
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
EOF
```
```bash
sudo systemctl daemon-reload
```
```bash
sudo systemctl start hello
```
```bash
systemctl status hello
```
Zobaczysz `Active: active (running)` i `Loaded: ... disabled`: usługa działa, ale nie jest włączona przy starcie.

**d) Sprawdź, że serwer odpowiada, i włącz usługę przy starcie:**
```bash
curl -sI http://127.0.0.1:8099 | head -1
```
```bash
sudo systemctl enable hello
```
```bash
systemctl is-enabled hello
```
`curl` wypisze linię z kodem `200`. `enable` wypisze, jakie dowiązanie utworzył (w katalogu `multi-user.target.wants`).

**e) Drop-in zamiast edycji oryginału:**
```bash
sudo systemctl edit hello
```
W edytorze wpisz dwie linie, zapisz i wyjdź:
```ini
[Service]
Environment=WERSJA=2
```
```bash
systemctl cat hello
```
Na końcu zobaczysz dopisany plik `hello.service.d/override.conf`. `systemctl edit` sam robi `daemon-reload`.

**f) Zależności i sprzątanie:**
```bash
systemctl list-dependencies multi-user.target | head -20
```
```bash
sudo systemctl disable --now hello
```
Pierwsza komenda pokaże drzewo unitów, których chce `multi-user.target`. Druga zatrzyma usługę i wyłączy ją
przy starcie. Plik usługi zostaw: przyda się w następnej lekcji.

## Sprawdź się

:::order{id=nowa-usluga}
question: "Ułóż kroki wdrożenia nowej usługi tak, żeby działała teraz i po restarcie serwera."
steps:
  - "Zapisz plik unitu w /etc/systemd/system/app.service"
  - "systemctl daemon-reload, żeby systemd wczytał nowy plik"
  - "systemctl enable --now app"
  - "systemctl status app, żeby sprawdzić, czy jest active (running)"
explanation: "Bez daemon-reload systemd nie zna nowego pliku, a bez enable usługa nie wstanie po restarcie."
:::

:::quiz_single{id=priorytet-katalogow}
question: "Plik `app.service` istnieje w `/usr/lib/systemd/system/` i w `/etc/systemd/system/`. Którego użyje systemd?"
options:
  - {text: "Tego z `/etc/systemd/system/`", correct: true}
  - {text: "Tego z `/usr/lib/systemd/system/`", correct: false, why: "To katalog pakietów i ma niższy priorytet niż /etc."}
  - {text: "Połączy oba pliki w jeden", correct: false, why: "Łączone są tylko drop-iny z katalogu `app.service.d/`. Pełny plik o tej samej nazwie zastępuje ten z niższego katalogu."}
explanation: "Kolejność: /etc, potem /run, potem /usr/lib. Dzięki temu administrator może nadpisać ustawienia z pakietu."
:::

:::quiz_single{id=status-failed}
question: "`systemctl status app` pokazuje `Active: failed (Result: exit-code)`. Jaki jest najlepszy następny krok?"
options:
  - {text: "`journalctl -u app` i przeczytanie ostatnich linii logu usługi", correct: true}
  - {text: "Restart serwera", correct: false, why: "Usługa prawdopodobnie znowu zakończy się tym samym błędem, a Ty dalej nie będziesz znać przyczyny."}
  - {text: "`systemctl enable app`", correct: false, why: "enable nie ma związku z błędem przy starcie procesu."}
explanation: "Wynik exit-code znaczy, że proces zakończył się niezerowym kodem wyjścia. Przyczyna jest zwykle w logach usługi, a te pokazuje journalctl."
:::

:::flashcard{id=reload-restart}
front: "Czym różni się `systemctl reload` od `systemctl restart`?"
back: "restart zatrzymuje proces i uruchamia nowy (krótka przerwa, zrywa połączenia). reload prosi działający proces o ponowne wczytanie konfiguracji bez zatrzymywania; działa tylko wtedy, gdy unit definiuje `ExecReload=`."
:::

:::flashcard{id=target}
front: "Co to jest target w systemd i co znaczy `WantedBy=multi-user.target`?"
back: "Target to unit, który grupuje inne unity i wyznacza etap startu systemu. `WantedBy=multi-user.target` w sekcji [Install] mówi, że po `systemctl enable` usługa ma startować razem z normalnym trybem serwera."
:::
