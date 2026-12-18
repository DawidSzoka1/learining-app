# Analizator logów serwera

Zespół utrzymania serwisu dostaje co godzinę zrzut logów z serwera HTTP i chce z niego szybko wyciągnąć kilka
liczb do raportu: które endpointy są najczęściej wywoływane, kiedy był największy ruch, jak szybko odpowiadają
poszczególne endpointy i ile było błędów w wybranych przedziałach czasu. Logi są duże, a raport ma powstawać
w ułamku sekundy. Napisz cztery funkcje analizatora.

## Dane

Log to lista `logi` krotek `(czas, endpoint, status, ms)`:

- `czas`: liczba całkowita, sekunda od początku doby pomiarowej; **lista jest posortowana rosnąco po czasie**
  (kilka wpisów może mieć ten sam czas),
- `endpoint`: napis, np. `"/api/items"`,
- `status`: kod odpowiedzi HTTP (liczba całkowita); **błąd** to status `>= 500`,
- `ms`: czas odpowiedzi w milisekundach.

Funkcje nie mogą zmieniać listy `logi`.

## Operacje

```python
def top_endpointy(logi, k) -> list[tuple[str, int]]
```
Zwraca `k` endpointów z największą liczbą wpisów jako pary `(endpoint, liczba)`, od największej liczby.
Przy remisie wcześniej jest endpoint mniejszy alfabetycznie (zwykłe porównanie napisów). Jeśli różnych
endpointów jest mniej niż `k`, zwraca wszystkie.

```python
def szczyt_ruchu(logi, w) -> tuple[int, int]
```
Okno o długości `w` sekund to przedział `[s, s + w - 1]` (oba końce włącznie). Zwraca `(liczba, start)`:
największą liczbę wpisów, jaka mieści się w jednym oknie, oraz najwcześniejszy `start`, **będący czasem
któregoś wpisu**, dla którego okno `[start, start + w - 1]` zawiera tyle wpisów.

```python
def percentyle(logi, p) -> dict[str, int]
```
Dla każdego endpointu zwraca `p`-ty percentyl jego czasów odpowiedzi metodą najbliższej rangi:
gdy endpoint ma `m` pomiarów posortowanych rosnąco `v[1] <= ... <= v[m]`, wynikiem jest `v[r]`,
gdzie `r = ⌈p · m / 100⌉`. Uwaga na zaokrąglenia: wynik ma być dokładny także dla dużych `m`.

```python
def bledy_w_przedzialach(logi, zapytania) -> list[int]
```
`zapytania` to lista par `(od, do)`, `od <= do`. Dla każdej pary zwraca liczbę wpisów ze statusem `>= 500`
i czasem `od <= czas <= do`. Wyniki w kolejności zapytań.

## Przykład

```python
logi = [
    (0, "/login", 200, 120),
    (1, "/api/items", 200, 40),
    (1, "/api/items", 500, 900),
    (3, "/login", 200, 80),
    (4, "/api/items", 200, 60),
    (10, "/health", 200, 5),
    (11, "/api/items", 503, 1000),
    (12, "/login", 401, 30),
]
top_endpointy(logi, 2)    # [("/api/items", 4), ("/login", 3)]
szczyt_ruchu(logi, 5)     # (5, 0)   okno [0, 4] zawiera czasy 0, 1, 1, 3, 4
szczyt_ruchu(logi, 1)     # (2, 1)   dwa wpisy w sekundzie 1
szczyt_ruchu(logi, 3)     # (3, 0)   trzy wpisy mają też okna od 1 i od 10, ale 0 jest najwcześniejsze
percentyle(logi, 50)      # {"/login": 80, "/api/items": 60, "/health": 5}
percentyle(logi, 75)      # {"/login": 120, "/api/items": 900, "/health": 5}
bledy_w_przedzialach(logi, [(0, 100), (2, 10), (1, 1), (11, 11)])   # [2, 0, 1, 1]
```

W `percentyle(logi, 50)` endpoint `/api/items` ma pomiary `40, 60, 900, 1000`, więc `r = ⌈50 · 4 / 100⌉ = 2`
i wynik to `60`. Status `401` nie jest błędem.

## Ograniczenia

| wielkość | zakres |
|---|---|
| liczba wpisów `n` | 1 ≤ n ≤ 200 000 |
| `czas` | 0 ≤ czas ≤ 10^9, niemalejący |
| liczba różnych endpointów `D` | 1 ≤ D ≤ n, nazwa do 30 znaków |
| `status` | 100 ≤ status ≤ 599 |
| `ms` | 1 ≤ ms ≤ 10^6 |
| `k` | 1 ≤ k ≤ 100 000 |
| `w` | 1 ≤ w ≤ 2 · 10^9 |
| `p` | liczba całkowita, 1 ≤ p ≤ 100 |
| liczba zapytań `q` | 0 ≤ q ≤ 100 000, 0 ≤ od ≤ do ≤ 10^9 |

## Wymagania

- **Czas:** każda funkcja na danych maksymalnych poniżej ok. 1 s w Pythonie. Rozwiązania, które dla każdego okna
  albo każdego zapytania przeglądają log od nowa, nie zmieszczą się w limitach.
- **Pamięć:** `szczyt_ruchu` O(1) dodatkowej pamięci (nie kopiuj logu ani listy czasów);
  `top_endpointy` O(D) dodatkowej pamięci; pozostałe funkcje O(n + q).

Testy ukryte porównują wyniki z prostą wersją wzorcową na losowych danych, sprawdzają przypadki brzegowe
(jeden wpis, wszystkie wpisy w tej samej sekundzie, okno szersze niż cały log) oraz czas i szczyt pamięci.

## Jak pracować

```bash
learn task get p01-analizator-logow      # kopiuje treść, rozwiazanie.py i testy publiczne
learn task test p01-analizator-logow     # testy publiczne (przykłady z treści)
learn task submit p01-analizator-logow   # testy ukryte: losowe, brzegowe, czas i pamięć
```
