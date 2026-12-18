---
id: c03-systemd-logi.l02
title: "Restart, logi w journalctl, timery i cgroups"
estimated_minutes: 45
objectives:
  - "Dobieram politykę restartu i wiem, kiedy systemd przestaje restartować usługę"
  - "Wiem, jak systemd zatrzymuje usługę (SIGTERM, limit czasu, SIGKILL)"
  - "Filtruję logi w journalctl po usłudze, czasie i poziomie"
  - "Piszę timer zamiast wpisu w cronie i wiem, czym są cgroups"
sources:
  - title: "Dokumentacja systemd: systemd.service (Restart=, TimeoutStopSec=)"
    url: "https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html"
    kind: docs
  - title: "Dokumentacja systemd: journalctl"
    url: "https://www.freedesktop.org/software/systemd/man/latest/journalctl.html"
    kind: docs
  - title: "Dokumentacja systemd: systemd.timer"
    url: "https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html"
    kind: docs
  - title: "Dokumentacja systemd: systemd.resource-control (cgroups)"
    url: "https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html"
    kind: docs
---
## Polityka restartu
Procesy padają: błąd w kodzie, brak pamięci, chwilowo niedostępna baza. systemd może sam uruchomić usługę
ponownie. Steruje tym `Restart=` w sekcji `[Service]`:

| Wartość | Kiedy systemd restartuje |
|---|---|
| `no` (domyślnie) | nigdy |
| `on-failure` | gdy proces zakończył się **błędem**: niezerowy kod wyjścia, zabicie sygnałem (np. SIGKILL, SIGSEGV), przekroczony limit czasu |
| `always` | po każdym zakończeniu procesu, także z kodem 0 |

Ważne szczegóły:

- Jeśli zatrzymasz usługę przez `systemctl stop`, systemd **nie** uruchomi jej ponownie, niezależnie od `Restart=`.
- Zakończenie przez SIGHUP, SIGINT, SIGTERM lub SIGPIPE systemd traktuje jako **czyste** wyjście. Dlatego
  `kill -TERM` na proces usługi z `Restart=on-failure` jej nie zrestartuje, a `kill -KILL` już tak.
- `RestartSec=` to przerwa przed kolejną próbą. Domyślnie tylko **100 ms**.

**Limit startów.** Usługa, która pada od razu po starcie, kręciłaby się w kółko. Dlatego jest ogranicznik
w sekcji `[Unit]`: `StartLimitBurst=` startów w czasie `StartLimitIntervalSec=`. Wartości domyślne to
**5 startów w 10 sekund**. Po przekroczeniu systemd przestaje restartować, a unit przechodzi w stan `failed`
(w `status` zobaczysz wynik `start-limit-hit`). Licznik zeruje `systemctl reset-failed nazwa`.

Praktyczny wniosek: `Restart=on-failure` z `RestartSec=5` to rozsądny początek dla własnej aplikacji. Przy
pięciosekundowej przerwie pięć startów nie zmieści się w 10 sekundach, więc systemd będzie próbował bez końca.

:::quiz_single{id=kill-term-restart}
question: "Usługa ma `Restart=on-failure`. Wysyłasz do jej głównego procesu `kill -TERM`, a proces od razu kończy pracę. Co zrobi systemd?"
options:
  - {text: "Nie zrestartuje usługi, bo zakończenie przez SIGTERM liczy się jako czyste wyjście", correct: true}
  - {text: "Zrestartuje usługę po 100 ms", correct: false, why: "Tak byłoby po SIGKILL albo po niezerowym kodzie wyjścia. SIGTERM jest na liście sygnałów uznawanych za czyste zakończenie."}
  - {text: "Oznaczy unit jako failed z wynikiem start-limit-hit", correct: false, why: "Ten wynik pojawia się dopiero po zbyt wielu startach w krótkim czasie."}
explanation: "Dokumentacja systemd.service: czyste wyjście to kod 0 oraz sygnały SIGHUP, SIGINT, SIGTERM i SIGPIPE. Jeśli chcesz restartu w każdym przypadku, użyj `Restart=always`."
:::

:::quiz_single{id=start-limit}
question: "Usługa z `Restart=always` i domyślnymi limitami pada natychmiast po każdym starcie. Co zobaczysz po kilku sekundach?"
options:
  - {text: "Unit w stanie failed, bo przekroczył 5 startów w 10 sekund i systemd przestał próbować", correct: true}
  - {text: "Usługę restartowaną w nieskończoność co 100 ms", correct: false, why: "Przed tym chroni ogranicznik StartLimitBurst i StartLimitIntervalSec."}
  - {text: "Automatyczny restart całego serwera", correct: false, why: "Domyślnie przekroczenie limitu nie uruchamia żadnej dodatkowej akcji (`StartLimitAction=none`)."}
explanation: "Przy RestartSec=100ms pięć prób mieści się w ułamku sekundy. Dlatego w praktyce zwiększa się RestartSec, a przyczyny szuka w journalctl."
:::

## Jak systemd zatrzymuje usługę
`systemctl stop app` (i `restart`, i wyłączanie systemu) działa tak:

1. Jeśli jest `ExecStop=`, systemd wykonuje tę komendę. Jeśli nie ma, od razu wysyła **SIGTERM**.
2. Czeka najwyżej `TimeoutStopSec=` (domyślnie **90 sekund**), aż procesy same się zakończą.
3. Jeśli nadal działają, wysyła **SIGKILL**.

To ten sam schemat co w `docker stop`: najpierw prośba, potem przymus. Stąd wymóg wobec każdej aplikacji
serwerowej: ma obsłużyć SIGTERM, czyli dokończyć bieżące żądania, zamknąć połączenia i wyjść (ang. graceful shutdown).

Sygnał dostają domyślnie **wszystkie procesy usługi**, nie tylko główny (`KillMode=control-group`). systemd wie,
które to procesy, bo każdą usługę trzyma w osobnej grupie cgroup. O tym pod koniec lekcji.

:::order{id=stop-kolejnosc}
question: "Ułóż, co się dzieje po `systemctl stop app`, gdy aplikacja ignoruje SIGTERM (unit bez ExecStop)."
steps:
  - "systemd wysyła SIGTERM do procesów usługi"
  - "systemd czeka do końca TimeoutStopSec (domyślnie 90 s)"
  - "systemd wysyła SIGKILL do procesów, które nadal działają"
  - "unit kończy w stanie failed z wynikiem timeout"
explanation: "Jeśli wyłączanie serwera „wisi” półtorej minuty na jednej usłudze, to zwykle właśnie usługa, która nie reaguje na SIGTERM."
:::

## Logi: journald i journalctl
Wszystko, co usługa wypisze na **stdout i stderr**, systemd domyślnie przechwytuje i zapisuje w dzienniku
(journal). Zbiera go demon `systemd-journald`. Dziennik zawiera też logi jądra i komunikaty z sysloga.
Jest w formacie binarnym, więc nie czyta się go przez `cat`, tylko przez `journalctl`.

Wniosek dla aplikacji: nie musi sama pisać do plików. Wystarczy wypisywać logi na stdout, a systemd dopisze
czas, nazwę unitu i PID. Tak samo działa to w Dockerze i Kubernetes.

Najważniejsze filtry (można je łączyć):

| Komenda | Co pokazuje |
|---|---|
| `journalctl -u nginx` | logi jednego unitu |
| `journalctl -u nginx -f` | podgląd na żywo (jak `tail -f`) |
| `journalctl -u nginx -n 50` | ostatnie 50 linii |
| `journalctl -u nginx --since "1 hour ago"` | od wskazanego czasu (jest też `--until`) |
| `journalctl -b` | tylko bieżące uruchomienie systemu; `-b -1` to poprzednie |
| `journalctl -p err` | wpisy o poziomie `err` **i poważniejsze** |
| `journalctl -k` | komunikaty jądra (jak `dmesg`) |
| `journalctl -o json-pretty` | pełne wpisy ze wszystkimi polami |

Poziomy (priorytety) są takie jak w syslogu, od najpoważniejszego: `emerg` (0), `alert` (1), `crit` (2),
`err` (3), `warning` (4), `notice` (5), `info` (6), `debug` (7). Im **mniejsza** liczba, tym poważniej.

Gdzie to leży: w `/var/log/journal/` (trwale) albo w `/run/log/journal/` (tylko w pamięci, znika po restarcie).
Przy domyślnym ustawieniu `Storage=auto` dziennik jest trwały, jeśli katalog `/var/log/journal/` istnieje.
Zajętość sprawdzisz przez `journalctl --disk-usage`, a stare wpisy usuniesz przez `journalctl --vacuum-time=7d`
albo `--vacuum-size=500M`.

:::quiz_single{id=journal-p}
question: "Co pokaże `journalctl -u app -p warning`?"
options:
  - {text: "Wpisy usługi app o poziomie warning oraz poważniejsze (err, crit, alert, emerg)", correct: true}
  - {text: "Tylko wpisy o poziomie dokładnie warning", correct: false, why: "Pojedynczy poziom w `-p` znaczy „ten i wszystkie poważniejsze”. Zakres podaje się jako `-p warning..warning`."}
  - {text: "Wpisy warning oraz mniej ważne (notice, info, debug)", correct: false, why: "Odwrotnie: filtr odcina wpisy mniej ważne."}
explanation: "Poziomy mają numery od 0 (emerg) do 7 (debug). `-p warning` to poziomy 0 do 4."
:::

:::cloze{id=journal-komenda}
text: "Logi usługi nginx z bieżącego uruchomienia systemu, na żywo: journalctl {{c1::-u}} nginx {{c2::-b}} {{c3::-f}}"
accept:
  c1: ["--unit"]
  c2: ["--boot"]
  c3: ["--follow"]
explanation: "-u wybiera unit, -b ogranicza do bieżącego bootu, -f dopisuje nowe wpisy na żywo."
:::

:::true_false{id=stdout-journal}
statement: "Żeby logi aplikacji trafiały do journala, aplikacja musi używać specjalnej biblioteki systemd."
answer: false
why: "Wystarczy pisać na stdout lub stderr. systemd domyślnie podłącza oba strumienie usługi do journala. Biblioteka jest potrzebna tylko do dodatkowych, ustrukturyzowanych pól."
:::

## Timery zamiast crona
**Timer** to unit, który o zadanym czasie uruchamia inny unit. Potrzebujesz dwóch plików o tej samej nazwie:
`backup.timer` domyślnie uruchamia `backup.service`.

```ini
# /etc/systemd/system/backup.service
[Unit]
Description=Kopia zapasowa

[Service]
Type=oneshot
ExecStart=/usr/local/bin/backup.sh
```

```ini
# /etc/systemd/system/backup.timer
[Unit]
Description=Kopia zapasowa co noc

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true

[Install]
WantedBy=timers.target
```

- `OnCalendar=` to czas kalendarzowy w formacie `DzieńTygodnia Rok-Miesiąc-Dzień Godzina:Minuta:Sekunda`.
  Gwiazdka znaczy „każdy”. Są skróty: `daily` to `*-*-* 00:00:00`, `Mon..Fri 03:00` to dni robocze o 3:00.
- `OnBootSec=10min` i `OnUnitActiveSec=1h` to czasy względne: 10 minut po starcie systemu, a potem co godzinę od ostatniego uruchomienia.
- `Persistent=true`: jeśli komputer był wyłączony w chwili zaplanowanego uruchomienia, timer nadrobi je zaraz po starcie (dotyczy tylko `OnCalendar=`).
- Timer nie jest co do sekundy: domyślne `AccuracySec=1min` pozwala systemd przesunąć start o najwyżej minutę.

Włącza się **timer**, nie usługę: `systemctl enable --now backup.timer`. Listę z czasem następnego uruchomienia
pokaże `systemctl list-timers`. Wyrażenie sprawdzisz bez czekania: `systemd-analyze calendar "Mon..Fri 03:00"`.

Co daje timer w porównaniu z cronem: logi zadania są w `journalctl -u backup`, zadanie można uruchomić ręcznie
(`systemctl start backup.service`), widać jego stan i wynik, a zadanie nie wystartuje drugi raz, gdy poprzednie
uruchomienie jeszcze trwa.

:::quiz_single{id=timer-enable}
question: "Masz `backup.service` (Type=oneshot, bez sekcji [Install]) i `backup.timer` z `WantedBy=timers.target`. Co włączyć, żeby kopia robiła się co noc także po restarcie serwera?"
options:
  - {text: "`systemctl enable --now backup.timer`", correct: true}
  - {text: "`systemctl enable --now backup.service`", correct: false, why: "To uruchomiłoby kopię raz, od razu. Usługa bez sekcji [Install] i tak nie da się włączyć przy starcie. Harmonogram jest w timerze."}
  - {text: "Nic, timery działają od razu po zapisaniu pliku", correct: false, why: "Timer to zwykły unit: trzeba go wczytać (daemon-reload) i uruchomić lub włączyć."}
explanation: "Timer jest unitem jak każdy inny. Włączony timer należy do `timers.target` i sam uruchamia usługę o tej samej nazwie."
:::

:::quiz_single{id=persistent}
question: "Laptop był wyłączony o 02:30, kiedy miał się uruchomić timer z `OnCalendar=*-*-* 02:30:00`. Od czego zależy, czy zadanie wykona się po włączeniu laptopa rano?"
options:
  - {text: "Od `Persistent=true` w sekcji [Timer]", correct: true}
  - {text: "Od `Restart=always` w usłudze", correct: false, why: "Restart= dotyczy procesu, który się zakończył, a nie pominiętego terminu."}
  - {text: "Od `AccuracySec=`", correct: false, why: "AccuracySec określa tylko dopuszczalne przesunięcie startu, domyślnie do minuty."}
explanation: "Z Persistent=true systemd zapisuje na dysku czas ostatniego uruchomienia i po starcie nadrabia pominięty termin. Domyślnie jest false."
:::

## cgroups w zarysie
**cgroup** (control group) to mechanizm jądra Linuksa, który łączy procesy w grupy i pozwala każdej grupie
**mierzyć i ograniczać zasoby**: CPU, pamięć, liczbę procesów, operacje na dysku.

systemd umieszcza każdą usługę we własnej grupie cgroup. Z tego wynikają trzy rzeczy, które już widziałeś:

- systemd zawsze wie, które procesy należą do usługi, nawet gdy proces się rozwidla (fork). Dlatego `stop` zabija wszystkie.
- `systemctl status` pokazuje zużycie pamięci i listę procesów usługi (linie `Memory:` i `CGroup:`).
- Na usługę można nałożyć limity w sekcji `[Service]`:

```ini
[Service]
MemoryMax=500M
CPUQuota=50%
TasksMax=100
```

`MemoryMax=` to twardy limit pamięci: gdy grupa go przekroczy i jądro nie ma czego zwolnić, mechanizm OOM killer
zabija proces **z tej grupy**, a nie losowy proces w systemie. `CPUQuota=50%` to najwyżej połowa czasu jednego
rdzenia (200% to dwa rdzenie). `TasksMax=` ogranicza liczbę procesów i wątków.

Grupy tworzą drzewo. Usługi systemowe są w `system.slice`, sesje użytkowników w `user.slice`. Drzewo pokaże
`systemd-cgls`, a zużycie na żywo `systemd-cgtop`.

Dlaczego to ważne: **kontenery używają dokładnie tego samego mechanizmu**. Limit pamięci w Dockerze
(`docker run --memory`) i `resources.limits` w Kubernetes to ustawienia cgroup. Kontener zabity za pamięć
(OOMKilled) to proces, który przekroczył limit swojej grupy.

:::quiz_single{id=memorymax}
question: "Usługa ma `MemoryMax=500M`. Aplikacja ma wyciek pamięci i przekracza limit. Co się stanie?"
options:
  - {text: "Jądro zabije proces z grupy cgroup tej usługi (OOM kill); inne usługi nie ucierpią", correct: true}
  - {text: "Aplikacja zostanie tylko spowolniona, ale nigdy zabita", correct: false, why: "Spowalnianie przez wymuszone zwalnianie pamięci to `MemoryHigh=`. `MemoryMax=` jest limitem twardym."}
  - {text: "systemd zabije dowolny proces w systemie, który zużywa najwięcej pamięci", correct: false, why: "Limit dotyczy jednej grupy cgroup, więc ofiara jest wybierana wewnątrz niej."}
explanation: "To ten sam mechanizm, który w Kubernetes daje status OOMKilled. Jeśli usługa ma Restart=on-failure, systemd uruchomi ją ponownie, bo zabicie przez SIGKILL to nie jest czyste wyjście."
:::

:::quiz_multi{id=cgroups-fakty}
question: "Które zdania o cgroups są prawdziwe?"
options:
  - {text: "systemd trzyma każdą usługę w osobnej grupie cgroup", correct: true}
  - {text: "Limity zasobów kontenerów Dockera to ustawienia cgroup", correct: true}
  - {text: "cgroups to funkcja systemd, bez systemd nie istnieją", correct: false, why: "cgroups to mechanizm jądra Linuksa. systemd jest tylko jednym z programów, które z niego korzystają."}
  - {text: "`CPUQuota=200%` jest błędem, bo maksimum to 100%", correct: false, why: "100% to jeden pełny rdzeń. 200% oznacza najwyżej dwa rdzenie."}
explanation: "cgroups ograniczają zasoby, a przestrzenie nazw (namespaces) izolują widok systemu. Kontener to połączenie obu mechanizmów jądra."
:::

## Ćwiczenia w terminalu (na komputerze)
Środowisko jak w poprzedniej lekcji: Linux z systemd i rootem. Jeśli zaczynasz od nowa, najpierw utwórz
`hello.service` z ćwiczenia c w poprzedniej lekcji i zrób `sudo systemctl daemon-reload`.

**a) Restart po awarii:**
```bash
sudo systemctl start hello
```
```bash
sudo systemctl kill --signal=SIGKILL hello
```
```bash
sleep 3; systemctl status hello
```
Usługa znowu ma stan `active (running)` z nowym PID, bo `Restart=on-failure` zadziałał po SIGKILL.

**b) SIGTERM to czyste wyjście:**
```bash
sudo systemctl kill --signal=SIGTERM hello
```
```bash
sleep 3; systemctl is-active hello
```
Tym razem zobaczysz `inactive`: systemd nie zrestartował usługi.

**c) Logi usługi:**
```bash
sudo systemctl start hello; curl -s http://127.0.0.1:8099 > /dev/null
```
```bash
journalctl -u hello -n 20 --no-pager
```
```bash
journalctl -u hello -p err -b --no-pager
```
Pierwszy `journalctl` pokaże starty, zatrzymania i wpis o zabiciu sygnałem. Drugi pokaże tylko wpisy o poziomie
`err` i poważniejsze (może być pusty).

**d) Logi w formacie JSON i zajętość dziennika:**
```bash
journalctl -u hello -n 1 -o json-pretty --no-pager
```
```bash
journalctl --disk-usage
```
W JSON-ie znajdź pola `_PID`, `_SYSTEMD_UNIT` i `PRIORITY`.

**e) Timer co minutę.** Utwórz dwa pliki:
```bash
sudo tee /etc/systemd/system/porzadki.service > /dev/null <<'EOF'
[Unit]
Description=Zapis daty do pliku (cwiczenie)

[Service]
Type=oneshot
ExecStart=/bin/sh -c 'date >> /tmp/porzadki.log'
EOF
```
```bash
sudo tee /etc/systemd/system/porzadki.timer > /dev/null <<'EOF'
[Unit]
Description=Uruchamia porzadki.service co minute

[Timer]
OnCalendar=*:0/1
Persistent=true

[Install]
WantedBy=timers.target
EOF
```
```bash
sudo systemctl daemon-reload
```
```bash
sudo systemctl enable --now porzadki.timer
```
```bash
systemctl list-timers porzadki.timer
```
Kolumna `NEXT` pokaże najbliższą pełną minutę. Odczekaj dwie minuty i sprawdź:
```bash
cat /tmp/porzadki.log
```
```bash
journalctl -u porzadki.service -n 6 --no-pager
```
W pliku są kolejne daty, a w dzienniku wpisy o starcie i zakończeniu zadania.

**f) Sprawdzanie wyrażeń czasu:**
```bash
systemd-analyze calendar "Mon..Fri 03:00"
```
Wypisze postać znormalizowaną `Mon..Fri *-*-* 03:00:00` i datę najbliższego uruchomienia.

**g) cgroup usługi:**
```bash
systemctl status hello | grep -A3 CGroup
```
```bash
cat /proc/$(systemctl show -p MainPID --value hello)/cgroup
```
Druga komenda wypisze ścieżkę kończącą się na `/system.slice/hello.service`: to grupa cgroup tej usługi.

**h) Sprzątanie:**
```bash
sudo systemctl disable --now porzadki.timer hello
```
```bash
sudo rm /etc/systemd/system/porzadki.* /etc/systemd/system/hello.service; sudo rm -rf /etc/systemd/system/hello.service.d; sudo systemctl daemon-reload
```

## Sprawdź się

:::match{id=restart-wartosci}
question: "Dopasuj ustawienie do zachowania"
pairs:
  - {left: "Restart=no", right: "systemd nigdy nie uruchamia usługi ponownie"}
  - {left: "Restart=on-failure", right: "restart po niezerowym kodzie wyjścia lub zabiciu sygnałem takim jak SIGKILL"}
  - {left: "Restart=always", right: "restart po każdym zakończeniu procesu, także z kodem 0"}
  - {left: "RestartSec=5", right: "pięć sekund przerwy przed kolejną próbą uruchomienia"}
explanation: "Żadna z tych polityk nie restartuje usługi zatrzymanej przez `systemctl stop`."
:::

:::quiz_single{id=poprzedni-boot}
question: "Serwer zrestartował się w nocy bez ostrzeżenia. Jak obejrzeć logi z uruchomienia, które skończyło się tym restartem?"
options:
  - {text: "`journalctl -b -1`", correct: true}
  - {text: "`journalctl -b`", correct: false, why: "Samo -b to bieżące uruchomienie, czyli logi już po restarcie."}
  - {text: "`journalctl -f`", correct: false, why: "-f pokazuje nowe wpisy na żywo, a nie historię sprzed restartu."}
explanation: "`-b -1` to poprzednie uruchomienie, `-b -2` jeszcze wcześniejsze. Działa tylko wtedy, gdy dziennik jest zapisywany trwale w /var/log/journal."
:::

:::flashcard{id=graceful}
front: "Co robi `systemctl stop` krok po kroku i jaki z tego wniosek dla aplikacji?"
back: "Wysyła SIGTERM do procesów usługi (albo wykonuje ExecStop), czeka do TimeoutStopSec (domyślnie 90 s), potem wysyła SIGKILL. Aplikacja powinna obsłużyć SIGTERM: dokończyć żądania, zamknąć połączenia i wyjść."
:::

:::flashcard{id=usluga-nie-wstaje}
front: "Usługa nie wstaje. Jakie trzy komendy uruchamiasz najpierw?"
back: "1) `systemctl status nazwa`: stan, wynik (np. exit-code, start-limit-hit), ostatnie logi. 2) `journalctl -u nazwa -b -n 50`: pełniejsze logi. 3) `systemctl cat nazwa`: co naprawdę jest w unicie razem z drop-inami."
:::
