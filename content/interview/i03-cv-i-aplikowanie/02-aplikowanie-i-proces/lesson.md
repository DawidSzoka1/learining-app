---
id: i03-cv-i-aplikowanie.l02
title: "Aplikowanie i proces rekrutacji w dużej firmie"
estimated_minutes: 30
objectives:
  - "Wiem, gdzie szukać ofert stażu i pracy dla juniora i jak nie przegapić naboru"
  - "Znam typowe etapy rekrutacji w dużej firmie i wiem, jak przygotować się do każdego"
  - "Prowadzę własną rekrutację jak projekt: arkusz, terminy, wnioski po każdym etapie"
  - "Wiem, jak zareagować na odrzucenie i co sprawdzić przed ponowną aplikacją"
sources:
  - title: "About Amazon: Your complete guide to the Amazon interview process"
    url: "https://aboutamazon.com/news/workplace/amazon-interview-guide"
    kind: article
  - title: "Tech Interview Handbook: Resume"
    url: "https://www.techinterviewhandbook.org/resume/"
    kind: article
---
## Skąd brać oferty
Najpewniejszym źródłem są **oficjalne strony kariery** firm. Tam są aktualne ogłoszenia, wymagania i opis
procesu. Większość dużych firm ma osobną sekcję dla studentów i absolwentów (staże, programy dla absolwentów).

Praktyczne zasady:
- **Ustaw alerty** na stronach kariery i w serwisach z ofertami, filtrując po lokalizacji i słowach
  „intern”, „graduate”, „junior”, „new grad”.
- **Sprawdzaj terminy w samym ogłoszeniu.** Nabory na staże bywają otwierane z dużym wyprzedzeniem
  i zamykane, gdy firma zbierze dość zgłoszeń. Daty różnią się między firmami i latami, więc nie polegaj
  na tym, kiedy nabór był w zeszłym roku.
- **Czytaj wymagania formalne**: status studenta, rok studiów, dostępność w określonych miesiącach,
  lokalizacja i prawo do pracy w danym kraju.
- **Nie rozpraszaj się na wiele ról w jednej firmie.** Tech Interview Handbook odradza aplikowanie naraz
  na bardzo różne stanowiska w tej samej firmie, np. inżynier oprogramowania i analityk danych.

Informacje o rekrutacji z forów i filmów traktuj jako relacje pojedynczych osób, a nie zasady.
Proces zmienia się w czasie i zależy od kraju, zespołu i poziomu stanowiska.

:::quiz_single{id=zrodlo}
question: "Na forum ktoś pisze, że nabór na staże w danej firmie zawsze startuje w tym samym miesiącu. Co robisz?"
options:
  - {text: "Ustawiam alert na oficjalnej stronie kariery i sprawdzam daty w aktualnym ogłoszeniu", correct: true}
  - {text: "Planuję aplikację na ten miesiąc i nie sprawdzam wcześniej", correct: false, why: "Terminy zmieniają się między latami i firmami. Ogłoszenie może się pojawić wcześniej i zamknąć, zanim zaczniesz szukać."}
  - {text: "Rezygnuję, bo termin już minął", correct: false, why: "Relacja z forum nie jest źródłem prawdy. Sprawdź oficjalną stronę i ustaw alert na kolejne nabory."}
explanation: "Oficjalna strona i treść ogłoszenia są jedynym pewnym źródłem terminów i wymagań."
:::

## Polecenia i profil
Wiele firm ma **programy poleceń** (referral): pracownik może zgłosić Twoją kandydaturę. Polecenie zwykle
sprawia, że zgłoszenie trafia do rekrutera z informacją od pracownika, ale nie zastępuje dalszych etapów.

Jak prosić o polecenie uczciwie:
- proś osoby, które **znają Twoją pracę** (kolega z projektu, prowadzący zajęcia, osoba z koła naukowego),
- wyślij konkretne ogłoszenie, CV i 2–3 zdania, dlaczego pasujesz,
- nie oczekuj polecenia od obcej osoby po jednej wiadomości.

**Profil LinkedIn i GitHub** muszą być spójne z CV: te same daty, stanowiska i projekty. Przypięte na GitHubie
powinny być repozytoria, do których linkujesz w CV, z README i instrukcją uruchomienia.

:::true_false{id=polecenie}
statement: "Polecenie przez pracownika gwarantuje zaproszenie na rozmowy techniczne."
answer: false
why: "Polecenie pomaga, żeby zgłoszenie zostało zauważone, ale decyzję o kolejnych etapach podejmuje proces rekrutacyjny firmy. CV i dopasowanie do stanowiska nadal decydują."
:::

## Etapy procesu na przykładzie
Etapy różnią się między firmami, ale ich ogólny kształt jest podobny. Przykład z oficjalnego przewodnika
Amazona (2025), opisującego proces ogólnie, nie tylko dla staży:

1. **Aplikacja** przez stronę kariery.
2. **Wstępna selekcja** (initial screening), w tym rozmowa telefoniczna, którą przewodnik opisuje jako pierwszy
   kontakt na żywo, trwający 30–45 minut.
3. **Przygotowanie do rozmów behawioralnych** opartych na zasadach przywództwa i metodzie STAR.
4. **Seria rozmów** (interview loop): według przewodnika od czterech do sześciu rozmów po 45–60 minut.
5. **Kontakt po rozmowach** i decyzja.

W wielu firmach, zwłaszcza przy stażach i stanowiskach dla absolwentów, jednym z wczesnych etapów bywa
**test online** z zadaniami programistycznymi. Czy i w jakiej formie wystąpi, sprawdzisz w ogłoszeniu
albo zapytasz rekrutera.

**Pytaj rekrutera o format.** To normalne i oczekiwane: ile rozmów, jakie rodzaje (kodowanie, behawioralne,
system design), w jakim narzędziu, czy kod będzie uruchamiany. Rekruterzy często wysyłają materiały
przygotowawcze, więc je przeczytaj.

:::order{id=etapy}
question: "Ułóż etapy procesu według oficjalnego przewodnika Amazona."
explanation: "Szczegóły zależą od stanowiska i kraju, ale kolejność od aplikacji przez wstępną selekcję do serii rozmów jest typowa dla dużych firm."
steps:
  - "Aplikacja przez stronę kariery"
  - "Wstępna selekcja z rozmową telefoniczną"
  - "Przygotowanie do rozmów behawioralnych"
  - "Seria kilku rozmów"
  - "Kontakt po rozmowach i decyzja"
:::

:::quiz_single{id=pytaj}
question: "Dostajesz zaproszenie na serię rozmów, ale nie wiesz, czy będzie runda system design. Co robisz?"
options:
  - {text: "Pytam rekrutera o liczbę i rodzaj rozmów oraz o materiały przygotowawcze", correct: true}
  - {text: "Nie pytam, żeby nie wyjść na nieprzygotowanego", correct: false, why: "Pytanie o format to normalna część procesu. Rekruterowi zależy na tym, żebyś pokazał się z najlepszej strony."}
  - {text: "Zakładam, że na pewno będzie, i przez tydzień uczę się tylko system design", correct: false, why: "Bez sprawdzenia możesz poświęcić czas na rundę, której nie będzie, i zaniedbać tę, która będzie. Format zależy od firmy i poziomu stanowiska."}
:::

## Jak przygotować się do każdego etapu
| Etap | Co sprawdzają | Jak się przygotować |
|---|---|---|
| Przegląd CV | dopasowanie do stanowiska | CV z lekcji 1, dopasowane do ogłoszenia |
| Rozmowa z rekruterem | motywacja, dostępność, wymagania formalne | „Opowiedz o sobie”, „dlaczego ta firma”, terminy dostępności |
| Test online | poprawność i wydajność kodu | zadania ze stoperem, przypadki brzegowe, bez podpowiedzi |
| Rozmowy z kodowania | rozwiązywanie problemu i komunikacja | plan z modułu o zadaniach algorytmicznych, ćwiczenie na głos |
| Rozmowy behawioralne | zachowanie w prawdziwych sytuacjach | bank 6–8 historii w STAR |

W rozmowie z rekruterem bądź konkretny w sprawach formalnych: od kiedy i na jak długo możesz pracować,
czy możesz pracować w danej lokalizacji. Nie podawaj dat, których nie jesteś pewien; lepiej powiedzieć
„sprawdzę plan zajęć i potwierdzę mailem”.

:::match{id=etap-przygotowanie}
question: "Dopasuj etap do najlepszego przygotowania."
explanation: "Każdy etap sprawdza coś innego, więc przygotowanie też jest inne. Bank historii i plan rozwiązywania zadań przydają się na kilku etapach naraz."
pairs:
  - {left: "Rozmowa z rekruterem", right: "krótkie „Opowiedz o sobie” i jasne terminy dostępności"}
  - {left: "Test online", right: "zadania ze stoperem i własne testy przypadków brzegowych"}
  - {left: "Rozmowa z kodowania", right: "rozwiązywanie zadań na głos według stałego planu"}
  - {left: "Rozmowa behawioralna", right: "bank historii w formacie STAR"}
:::

## Rekrutacja jako projekt
Rekrutacja do kilku firm naraz to kilkanaście terminów i wersji CV. Prowadź **arkusz**:

| Kolumna | Po co |
|---|---|
| Firma i stanowisko, link do ogłoszenia | żeby wrócić do wymagań przed rozmową |
| Data aplikacji i wersja CV | żeby wiedzieć, co rekruter widział |
| Etap i data następnego kroku | żeby nie przegapić terminu testu |
| Osoba kontaktowa | żeby wiedzieć, do kogo pisać |
| Notatki po etapie | pytania, które padły, i co poszło słabo |

Po każdej rozmowie zapisz w ciągu godziny: jakie były pytania, gdzie utknąłeś, co poprawić. Te notatki
są najlepszym materiałem do dalszej nauki.

Jeśli w terminie podanym przez rekrutera nie ma odpowiedzi, wyślij krótką, uprzejmą wiadomość z pytaniem
o status.

:::quiz_multi{id=arkusz}
question: "Po co zapisywać notatki zaraz po każdej rozmowie?"
options:
  - {text: "Żeby wiedzieć, jakie tematy powtórzyć przed kolejnymi rozmowami", correct: true}
  - {text: "Żeby zapamiętać, jakie pytania dodatkowe padły do Twoich historii", correct: true}
  - {text: "Żeby publikować pytania z rozmowy w internecie wbrew zobowiązaniu do poufności", correct: false, why: "Jeśli podpisałeś zobowiązanie do poufności, publikowanie pytań je łamie. Notatki są dla Ciebie."}
  - {text: "Żeby przy kolejnej rozmowie czytać z nich odpowiedzi", correct: false, why: "Notatki służą do nauki między rozmowami, a nie do czytania podczas rozmowy."}
:::

## Odrzucenie
Odrzucenia są normalną częścią szukania pracy, także dla osób, które później dostają się do tej samej firmy.
Co zrobić:

1. **Podziękuj** krótko i zapytaj, czy możesz dostać informację zwrotną. Nie każda firma jej udziela,
   więc nie naciskaj.
2. **Przejrzyj notatki** i nazwij konkretnie, co poszło słabo: algorytmy (który typ zadania?), komunikacja,
   historie behawioralne, CV.
3. **Zaplanuj poprawę** w tej części, np. dwa tygodnie zadań z grafów albo przepisanie trzech historii.
4. **Sprawdź zasady ponownej aplikacji** w danej firmie (zapytaj rekrutera) i aplikuj znowu, gdy będziesz
   lepiej przygotowany.

Nie oceniaj siebie po jednym wyniku. Rozmowa to próbka z 45 minut, a na wynik wpływa też losowość zadania
i dopasowanie do zespołu.

## Sprawdź się

:::quiz_single{id=odrzucenie}
question: "Po odrzuceniu z notatek wynika, że w obu rozmowach z kodowania utknąłeś na zadaniach z grafów. Co jest najlepszym następnym krokiem?"
options:
  - {text: "Zaplanować kilka tygodni zadań z grafów, ćwiczonych na głos, i aplikować ponownie zgodnie z zasadami firmy", correct: true}
  - {text: "Uznać, że duże firmy nie są dla mnie", correct: false, why: "Jedno odrzucenie wskazuje konkretną lukę, którą da się uzupełnić. To informacja, a nie wyrok."}
  - {text: "Od razu aplikować na inne stanowisko w tej samej firmie bez zmian w przygotowaniu", correct: false, why: "Bez poprawy przygotowania wynik będzie podobny. Tech Interview Handbook odradza też aplikowanie naraz na wiele różnych ról w jednej firmie."}
explanation: "Notatki po rozmowie zamieniają odrzucenie w plan nauki."
:::

:::true_false{id=forum}
statement: "Relacje kandydatów z forów są pewnym źródłem informacji o aktualnych etapach i terminach rekrutacji w danej firmie."
answer: false
why: "To relacje pojedynczych osób z różnych lat, krajów i stanowisk. Proces się zmienia. Pewne informacje są w ogłoszeniu, na oficjalnej stronie kariery i u rekrutera."
:::

:::cloze{id=loop-cloze}
text: "Według oficjalnego przewodnika Amazona seria rozmów (interview loop) to od czterech do {{c1::sześciu}} rozmów, każda trwająca 45–60 minut."
accept: {c1: ["6", "szesc"]}
explanation: "Przewodnik opisuje proces ogólnie. Liczba rozmów na staż lub stanowisko juniora może być inna, więc zawsze potwierdź ją u rekrutera."
:::

:::flashcard{id=arkusz-flash}
front: "Co zapisywać w arkuszu rekrutacji?"
back: "Firma, stanowisko, link do ogłoszenia, data aplikacji, wersja CV, obecny etap, data następnego kroku, osoba kontaktowa i notatki po każdym etapie (pytania, które padły, co poprawić)."
:::
