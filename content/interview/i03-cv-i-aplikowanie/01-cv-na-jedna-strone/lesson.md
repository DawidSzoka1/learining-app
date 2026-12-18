---
id: i03-cv-i-aplikowanie.l01
title: "CV na jedną stronę z mierzalnym wynikiem"
estimated_minutes: 35
objectives:
  - "Układam jednostronicowe CV w kolejności odpowiedniej dla studenta i juniora"
  - "Piszę punkty według formuły X-Y-Z: osiągnięcie, miara, sposób"
  - "Opisuję projekty tak, żeby było widać moją pracę, technologię i wynik w liczbach"
  - "Dopasowuję CV do ogłoszenia bez upychania słów kluczowych"
sources:
  - title: "Tech Interview Handbook: Resume"
    url: "https://www.techinterviewhandbook.org/resume/"
    kind: article
  - title: "Inc.: Google recruiters say these 5 resume tips will improve your odds (2019)"
    url: "https://www.inc.com/bill-murphy-jr/google-recruiters-say-these-5-resume-tips-including-x-y-z-formula-will-improve-your-odds-of-getting-hired-at-google.html"
    kind: article
  - title: "About Amazon: Your complete guide to the Amazon interview process"
    url: "https://aboutamazon.com/news/workplace/amazon-interview-guide"
    kind: article
---
## Po co jest CV
CV ma jedno zadanie: przekonać osobę, która je przegląda, żeby zaprosiła Cię na rozmowę. Ta osoba ma
wiele zgłoszeń i niewiele czasu na każde, więc CV musi dać się **przejrzeć wzrokiem** w kilkanaście sekund
i od razu pokazać to, co najważniejsze.

Dlatego dla studenta i juniora: **jedna strona**. Tech Interview Handbook mówi wprost: używaj jednej strony,
bo kilka najlepszych osiągnięć działa lepiej niż wiele przeciętnych. Wskazówki rekruterów Google relacjonowane
przez Inc. (2019) też mówią o jednej stronie, z możliwością drugiej dla kandydatów technicznych z wieloma
projektami. Na Twoim etapie druga strona prawie zawsze oznacza, że nie wybrałeś tego, co najważniejsze.

Wiele firm przyjmuje zgłoszenia przez system do zarządzania rekrutacją (ATS, applicant tracking system),
który odczytuje tekst z pliku. Stąd praktyczne zasady formatu:
- prosty układ w jednej kolumnie, standardowa czcionka, bez tabel i grafik,
- plik **PDF** utworzony z edytora tekstu (Word, Google Docs, LaTeX), w którym da się zaznaczyć tekst,
- czytelne nagłówki sekcji: Education, Experience, Projects, Skills.

:::quiz_single{id=dlugosc}
question: "Student z jedną pracą juniorską i czterema projektami ma CV na dwie strony. Co poprawić?"
options:
  - {text: "Skrócić do jednej strony, zostawiając najmocniejsze projekty i punkty z wynikami", correct: true}
  - {text: "Nic, więcej treści pokazuje więcej doświadczenia", correct: false, why: "Osoba przeglądająca CV ma mało czasu. Przeciętne punkty zasłaniają najlepsze, a druga strona często nie jest czytana."}
  - {text: "Zmniejszyć czcionkę do 7 punktów, żeby wszystko zmieściło się na jednej stronie", correct: false, why: "Tekst staje się nieczytelny. Tech Interview Handbook zaleca czcionkę co najmniej 10 pt. Trzeba wybierać treść, a nie ją ściskać."}
explanation: "Jedna strona wymusza wybór. Kilka mocnych punktów jest lepszych niż wiele średnich."
:::

## Struktura
Kolejność sekcji dla studenta lub osoby z krótkim stażem:

1. **Dane kontaktowe**: imię i nazwisko, e-mail, telefon, miasto, link do GitHuba i LinkedIn. Bez adresu
   zamieszkania i daty urodzenia.
2. **Wykształcenie** (Education): uczelnia, kierunek, stopień, przewidywana data ukończenia. Dla studentów
   Tech Interview Handbook i wskazówki rekruterów Google stawiają tę sekcję na początku.
3. **Doświadczenie** (Experience): praca, staże, od najnowszych. Firma, stanowisko, daty, 2–4 punkty.
4. **Projekty** (Projects): 2–3 najlepsze, z linkiem do kodu.
5. **Umiejętności** (Skills): języki, frameworki, narzędzia. Tylko to, o czym umiesz rozmawiać.

Czego nie dodawać: celu zawodowego w stylu „szukam ambitnej pracy w dynamicznej firmie”, listy cech
(„komunikatywny, pracowity”) bez dowodów, umiejętności na poziomie „kiedyś widziałem”. Jeśli ogłoszenie
prosi o konkretny element, np. zgodę na przetwarzanie danych osobowych, dodaj go zgodnie z treścią ogłoszenia.

:::order{id=sekcje}
question: "Ułóż sekcje CV studenta w zalecanej kolejności (od góry)."
explanation: "U studenta wykształcenie jest jednym z najmocniejszych argumentów, więc trafia wysoko. Umiejętności na końcu, bo i tak powinny być widoczne w punktach doświadczenia i projektów."
steps:
  - "Dane kontaktowe z linkiem do GitHuba"
  - "Wykształcenie"
  - "Doświadczenie"
  - "Projekty"
  - "Umiejętności"
:::

:::quiz_multi{id=usun}
question: "Które elementy warto usunąć z CV juniora aplikującego do dużej firmy technologicznej?"
options:
  - {text: "„Cel zawodowy: rozwój w dynamicznej firmie”", correct: true}
  - {text: "Lista cech: „komunikatywny, kreatywny, odporny na stres”", correct: true}
  - {text: "Technologia, której użyłeś raz w samouczku i nie umiesz o niej rozmawiać", correct: true}
  - {text: "Link do GitHuba z projektami", correct: false, why: "Dla kandydata technicznego to jeden z najważniejszych elementów. Wskazówki rekruterów Google radzą umieścić go przy danych kontaktowych."}
  - {text: "Przewidywana data ukończenia studiów", correct: false, why: "Przy stażach i stanowiskach dla absolwentów to ważna informacja dla rekrutera."}
:::

## Punkty według formuły X-Y-Z
Najważniejsza część CV to punkty pod każdą pracą i projektem. Słaby punkt opisuje **obowiązki**: „Odpowiedzialny
za backend w Django”. Dobry opisuje **osiągnięcie**.

Formuła z wskazówek rekruterów Google (Inc., 2019; jej autorstwo przypisuje się Laszlo Bockowi, byłemu
wiceprezesowi Google do spraw personalnych):

> Accomplished [X] as measured by [Y], by doing [Z].

Czyli: osiągnąłem **X** (co się zmieniło), mierzone przez **Y** (liczba), dzięki **Z** (co zrobiłem).

Przykład przebudowy (liczby są tu przykładowe, w swoim CV wpisujesz tylko własne, prawdziwe):
- Słabo: „Pracowałem nad wydajnością API”.
- Dobrze: „Skróciłem czas odpowiedzi endpointu listy zamówień z 1,8 s do 200 ms (p95), usuwając
  zapytania N+1 przez `select_related` i dodając indeks w PostgreSQL”.

Przewodnik Amazona po rekrutacji opisuje podobny test, który stosują rekruterzy: pytanie „so what?”
(„i co z tego?”). Nie wystarczy wymienić, co zrobiłeś; trzeba pokazać skutek.

Zaczynaj punkty od **czasownika w czasie przeszłym** (zbudowałem, skróciłem, zautomatyzowałem, wdrożyłem).
CV do firm międzynarodowych piszesz zwykle po angielsku: Built, Reduced, Automated, Migrated.

:::quiz_single{id=xyz}
question: "Który punkt najlepiej spełnia formułę X-Y-Z?"
options:
  - {text: "„Zautomatyzowałem wdrożenia przez pipeline w GitHub Actions z testami, skracając wydanie wersji z ok. 1 h ręcznej pracy do 10 min”", correct: true}
  - {text: "„Odpowiedzialny za CI/CD”", correct: false, why: "To obowiązek, a nie osiągnięcie. Brak wyniku i miary."}
  - {text: "„Znam GitHub Actions, Dockera i Kubernetesa”", correct: false, why: "To lista narzędzi. Nie mówi, co dzięki nim zrobiłeś ani z jakim skutkiem."}
explanation: "X: szybsze wydania. Y: z około godziny do 10 minut. Z: pipeline z testami. Rekruter widzi skutek, skalę i umiejętność."
:::

:::true_false{id=liczby-prawdziwe}
statement: "Jeśli nie znasz dokładnego efektu swojej pracy, możesz wpisać do CV liczbę „na oko”, bo i tak nikt tego nie sprawdzi."
answer: false
why: "O każdy punkt w CV rekruter może zapytać na rozmowie. Liczba bez pokrycia podważa całe CV. Jeśli nie masz pomiaru, opisz skalę uczciwie (np. liczbę użytkowników, rozmiar danych) albo zmierz efekt teraz, np. czas odpowiedzi przed i po zmianie w swoim projekcie."
:::

## Projekty z liczbami
Dla studenta projekty często ważą tyle co doświadczenie. Tech Interview Handbook radzi pokazać co najmniej
dwa projekty z opisem Twojego wkładu i linkiem do kodu.

Dobry opis projektu w CV:
- **nazwa z linkiem** do repozytorium albo działającej wersji,
- **technologie** w jednej linii (wskazówki rekruterów Google radzą pokazać języki przy każdym projekcie),
- **1–3 punkty X-Y-Z**: co zbudowałeś, w jakiej skali, z jakim wynikiem.

Skąd wziąć liczby w projekcie, który nie ma użytkowników: zmierz go. Czas odpowiedzi przed i po optymalizacji,
liczba testów i czas ich wykonania, rozmiar przetwarzanych danych, liczba zapytań na sekundę w teście
obciążeniowym, czas budowania obrazu Dockera przed i po zmianie. To prawdziwe liczby, które sam wytworzyłeś
i umiesz obronić na rozmowie.

Repozytorium, do którego linkujesz, też jest oceniane: README z opisem, instrukcją uruchomienia i decyzjami
projektowymi, testy, czytelna historia commitów. Lepiej dwa dopracowane repozytoria niż dziesięć porzuconych.

:::quiz_single{id=projekt}
question: "Który opis projektu w CV jest najmocniejszy?"
options:
  - {text: "„Skracacz linków (Django, PostgreSQL, Redis): cache-aside skrócił p95 przekierowania z 40 do 5 ms w teście obciążeniowym k6; 92% pokrycia testami” z linkiem do repozytorium", correct: true}
  - {text: "„Aplikacja webowa w Django” bez linku", correct: false, why: "Nie wiadomo, co robi, co w niej było trudne ani czy w ogóle istnieje."}
  - {text: "„Bardzo zaawansowany projekt z użyciem wielu nowoczesnych technologii”", correct: false, why: "Przymiotniki bez faktów. Rekruter nie ma czego ocenić."}
explanation: "Liczby w przykładzie są ilustracją. Ważny jest kształt: technologie, Twoje działanie, zmierzony efekt i link do kodu, który można obejrzeć."
:::

:::quiz_multi{id=skad-liczby}
question: "Masz własny projekt bez użytkowników. Skąd wziąć uczciwe liczby do CV?"
options:
  - {text: "Zmierzyć czas odpowiedzi przed i po optymalizacji", correct: true}
  - {text: "Przeprowadzić test obciążeniowy i podać osiągnięte zapytania na sekundę", correct: true}
  - {text: "Podać liczbę testów i pokrycie kodu z raportu narzędzia", correct: true}
  - {text: "Wpisać szacowaną liczbę użytkowników, „gdyby projekt był popularny”", correct: false, why: "To liczba wymyślona, a nie zmierzona. Na pytanie „skąd ta liczba?” nie będzie dobrej odpowiedzi."}
:::

## Dopasowanie do ogłoszenia
Jedno CV wysyłane wszędzie działa gorzej niż wersja dopasowana do ogłoszenia. Tech Interview Handbook radzi
używać języka z ogłoszenia; wskazówki rekruterów Google (Inc.) też zalecają dopasowanie CV do stanowiska.

Jak to zrobić w 15 minut:
1. Z ogłoszenia wypisz wymagania techniczne i obowiązki.
2. Sprawdź, które z nich masz w CV. Jeśli coś robiłeś, ale nazwałeś inaczej, użyj nazwy z ogłoszenia
   (np. „REST API” zamiast „endpointy”).
3. Przesuń najbardziej pasujący projekt wyżej.

Granica: **nie upychaj słów kluczowych**. Przewodnik Amazona ostrzega przed nadmiernym wypełnianiem CV
słowami kluczowymi, a Tech Interview Handbook pisze, żeby nie robić tego na siłę. Każde słowo w CV musi mieć
pokrycie w tym, co umiesz.

Na koniec: przeczytaj CV na głos albo daj je komuś do przeczytania. Literówka w nazwie technologii
w CV programisty wygląda źle.

## Sprawdź się

:::match{id=przebudowa}
question: "Dopasuj słaby punkt CV do jego problemu."
explanation: "Dobry punkt ma czasownik, konkretne działanie, liczbę i skutek. Każdy z tych słabych punktów pomija co najmniej jeden z tych elementów."
pairs:
  - {left: "„Odpowiedzialny za backend”", right: "opisuje obowiązek zamiast osiągnięcia"}
  - {left: "„Poprawiłem wydajność aplikacji”", right: "brak miary: o ile i jak zmierzone"}
  - {left: "„Python, Java, C++, Go, Rust, Haskell”", right: "lista bez dowodu, że umiesz o tym rozmawiać"}
  - {left: "„Pracowaliśmy nad nowym modułem”", right: "nie wiadomo, co zrobił kandydat"}
:::

:::cloze{id=xyz-cloze}
text: "Formuła X-Y-Z: osiągnąłem {{c1::X}}, mierzone przez {{c2::Y}}, dzięki temu, że zrobiłem {{c3::Z}}."
accept: {c1: ["x"], c2: ["y"], c3: ["z"]}
explanation: "Po angielsku: „Accomplished [X] as measured by [Y], by doing [Z]”. X to skutek, Y to liczba, Z to Twoje działanie."
:::

:::true_false{id=jedno-cv}
statement: "Najlepiej przygotować jedno uniwersalne CV i wysyłać je bez zmian na wszystkie ogłoszenia."
answer: false
why: "Dopasowanie do ogłoszenia (kolejność projektów, nazewnictwo z ogłoszenia) zwiększa szansę, że osoba przeglądająca CV od razu zobaczy pasujące doświadczenie. Treść musi pozostać prawdziwa."
:::

:::flashcard{id=cv-checklista}
front: "Lista kontrolna CV juniora"
back: "Jedna strona, PDF z zaznaczalnym tekstem, prosty układ w jednej kolumnie. Kontakt z GitHubem. Wykształcenie wysoko. Punkty od czasownika, według X-Y-Z, z prawdziwymi liczbami. 2–3 projekty z technologiami i linkiem. Umiejętności tylko te, o których umiesz rozmawiać. Dopasowane do ogłoszenia, bez upychania słów kluczowych. Bez literówek."
:::
