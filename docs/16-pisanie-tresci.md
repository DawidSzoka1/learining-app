# 16. Jak pisać i weryfikować treść (dla ludzi i dla agentów LLM)

Treść żyje w `content/`. Format opisuje [04-format-tresci.md](04-format-tresci.md), a schemat i reguły są w kodzie:
`cli/learn_cli/content.py` (modele Pydantic + walidator). Ten dokument to praktyczne zasady jakości.

## Najważniejsza zasada: nic nie trafia do nauki bez sprawdzenia

| Rodzaj treści | Jak jest sprawdzana |
|---|---|
| zadanie z kodem | `solution.py` przechodzi `tests_public.py` i `tests_hidden.py`; `starter.py` nie przechodzi testów publicznych (walidator) |
| testy ukryte | **losowe porównanie z niezależną, prostą wersją wzorcową** (brute force) napisaną w samym pliku testów; testy czasu (`w_czasie`) i pamięci (`szczyt_pamieci`) tam, gdzie treść wymaga złożoności |
| limit złożoności | jeśli istnieje `slow_solution.py` (poprawne, ale wolne rozwiązanie), MUSI oblać testy o nazwie zawierającej `wydajnosc` (walidator to sprawdza) |
| `code_output` | walidator uruchamia kod i porównuje wypisany tekst z `answer`; dystraktor równy wynikowi to błąd |
| `find_bug` | autor uruchamia wersję z błędem i po poprawce (skrypt w /tmp) i opisuje DOKŁADNIE to, co się dzieje |
| quiz, prawda/fałsz | fakty sprawdzone w dokumentacji (docs.python.org, man, RFC, dokumentacja narzędzia); przy wątpliwości: krótki eksperyment w Pythonie/terminalu |
| kursy i linki | strona kursu otwarta i przeczytana; pole `verified` = data + co sprawdzono |

Polecenia:

```bash
learn content validate                 # wszystko (uruchamia rozwiązania, kilka minut)
learn content validate --only a05      # tylko rozwiązania z id zaczynającym się od a05 (reszta bez uruchamiania)
learn content validate --no-run        # tylko schemat i reguły, sekundy
learn content build                    # walidacja + frontend/public/content.json
```

## Zadania z kodem (`.../tasks/<slug>/`)

- `README.md`: treść po polsku, przykłady, zasady brzegowe, wymagana złożoność. W zadaniach z modułu tematycznego
  temat jest znany; w powtórkach mieszanych i projektach **nie podajemy nazwy algorytmu**, tylko dane i limity.
- `starter.py`: sygnatury + docstringi, ciało `raise NotImplementedError`.
- `tests_public.py`: `from rozwiazanie import *` (plik użytkownika nazywa się `rozwiazanie.py`).
- `tests_hidden.py`: importuje z `rozwiazanie` i z `testhelpers` (`w_czasie(fn, limit_s, opis)`,
  `szczyt_pamieci(fn) -> (wynik, bajty)`, `bez_wywolan(modul, "sorted", ...)`). Zawsze stały seed `random.Random(N)`.
  - Limity czasu z dużym zapasem: rozwiązanie wzorcowe ma się mieścić co najmniej 4× poniżej limitu, a rozwiązanie
    o gorszej klasie złożoności ma go przekraczać wielokrotnie. Dane nie mogą być budowane wewnątrz mierzonej lambdy.
  - `szczyt_pamieci`: wejście buduj PRZED pomiarem (wycinek w lambdzie też się liczy).
- `solution.py`: rozwiązanie wzorcowe z komentarzem: idea, czas, pamięć.
- `task.yaml`: `hints` (3 podpowiedzi od ogólnej do konkretnej, bez gotowego kodu), `pattern` (pokazywany dopiero
  po zaliczeniu), `complexity` (`{czas: ..., pamięć: ...}`).
- Pomocnicze klasy (np. `Wezel`) w `pomocnicze.py` obok testów.

## Pytania w lekcjach (bloki `:::typ{id=...}` w `lesson.md`)

- 8–12 pytań na lekcję, różne typy: `quiz_single`, `quiz_multi`, `true_false`, `cloze`, `match`, `order`,
  `code_output`, `find_bug`, `flashcard`. Pytania mają sprawdzać **rozumienie** (złożoność, wybór struktury, przypadki
  brzegowe, „co się stanie, gdy…”), nie pamięć słówek.
- Każda błędna odpowiedź ma `why`: dlaczego to nie to. Każde pytanie ma `explanation` albo `why`.
- Pytania są oglądane na telefonie: krótko, kod najwyżej ok. 15 linii, bez poziomego przewijania ponad ok. 60 znaków.
- `cloze`: luka nie może być wewnątrz `kodu` (walidator to odrzuca); warianty odpowiedzi w `accept`.
- YAML: teksty z dwukropkiem, cudzysłowem albo backtickiem w cudzysłowach; kod w bloku `|`.
- Styl: po polsku, prosto, pełne zdania, terminy po angielsku w nawiasie przy pierwszym użyciu.

## Projekty łączące algorytmy (`content/projects/<id>/`)

`project.yaml` (`kind: algo`), `README.md`, `starter.py`, `tests_public.py`, `tests_hidden.py`, `solution.py`,
`slow_solution.py`. Treść podaje tylko: kontekst, format wejścia i wyjścia, operacje, ograniczenia (n, q, zakres
wartości) i limity czasu/pamięci. **Nie podaje** nazw struktur ani algorytmów. Techniki są w `techniques_revealed`
(widoczne po zaliczeniu).
