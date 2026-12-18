# Sieć serwerów: opóźnienia i awarie łączy

Operator małego centrum danych ma serwery połączone łączami o znanych opóźnieniach. Zespół sieciowy potrzebuje
narzędzia, które: liczy najmniejsze opóźnienie z wybranego serwera do wszystkich innych, podaje najszybszą trasę
między dwoma serwerami, po serii awarii łączy mówi, na ile niezależnych „wysp” rozpadła się sieć, oraz wylicza
najtańszy zestaw łączy, który wystarczy, żeby wszystkie serwery były połączone (reszta może iść do serwisu).

## Dane

- `n`: liczba serwerów, numery `0, 1, ..., n - 1`,
- `lacza`: lista krotek `(a, b, w)`, `a != b`: łącze **dwukierunkowe** między `a` i `b` o opóźnieniu `w`
  mikrosekund (`w >= 1`). Między tą samą parą może być kilka łączy. Łącze ma indeks równy jego pozycji na liście.

Opóźnienie trasy to suma opóźnień łączy na niej. Funkcje nie mogą zmieniać list wejściowych.

## Operacje

```python
def opoznienia(n, lacza, zrodlo) -> list[int]
```
Lista długości `n`: najmniejsze opóźnienie trasy z `zrodlo` do każdego serwera; `0` dla samego źródła,
`-1` dla serwerów nieosiągalnych.

```python
def trasa(n, lacza, a, b) -> tuple[int, list[int]] | None
```
`(opóźnienie, serwery)`: najmniejsze opóźnienie z `a` do `b` i lista kolejnych serwerów takiej trasy
(od `a` do `b` włącznie). Jeśli najszybszych tras jest kilka, poprawna jest każda. `None`, gdy `b` jest
nieosiągalny; dla `a == b` wynik to `(0, [a])`.

```python
def skladowe_po_awariach(n, lacza, awarie) -> list[int]
```
`awarie` to lista **różnych** indeksów łączy, które psują się po kolei (zepsute łącze już nie wraca).
Zwraca listę tej samej długości: po `i`-tej awarii, na ile spójnych części (grup serwerów, między którymi da się
przesłać dane, także przez inne serwery) dzieli się sieć. Pojedynczy serwer bez działających łączy to osobna część.

```python
def koszt_szkieletu(n, lacza) -> int
```
Najmniejsza suma opóźnień zbioru łączy, który sam łączy wszystkie serwery (każdy z każdym przez jakąś trasę).
`-1`, gdy nawet wszystkie łącza tego nie zapewniają. Dla `n = 1` wynik to `0`.

## Przykład

```python
lacza = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 5), (2, 3, 8), (3, 4, 3), (4, 0, 20)]
#  indeksy:   0          1          2          3          4          5          6

opoznienia(6, lacza, 0)        # [0, 3, 1, 8, 11, -1]   (serwer 5 nie ma łączy)
trasa(6, lacza, 0, 4)          # (11, [0, 2, 1, 3, 4])
trasa(6, lacza, 0, 5)          # None
skladowe_po_awariach(6, lacza, [4, 3, 5])   # [2, 2, 3]
koszt_szkieletu(6, lacza)      # -1    (serwera 5 nie da się podłączyć)
koszt_szkieletu(5, lacza)      # 11    (łącza 1, 2, 5, 3: 1 + 2 + 3 + 5)
```

W `skladowe_po_awariach`: na początku części są dwie (`{0, 1, 2, 3, 4}` i `{5}`). Po awarii łącza 4 (2–3)
serwer 3 jest nadal osiągalny przez 1–3. Po awarii łącza 3 (1–3) nadal przez 3–4–0. Po awarii łącza 5 (3–4)
serwer 3 zostaje sam: 3 części.

## Ograniczenia

| wielkość | zakres |
|---|---|
| liczba serwerów `n` | 1 ≤ n ≤ 50 000 |
| liczba łączy `m` | 0 ≤ m ≤ 100 000 |
| opóźnienie `w` | 1 ≤ w ≤ 10^6 |
| liczba awarii | 0 ≤ len(awarie) ≤ m |

Sieć może mieć postać długiego łańcucha (50 000 serwerów jeden za drugim).

## Wymagania

- **Czas:** `opoznienia` i `trasa` w O((n + m) log m), `skladowe_po_awariach` i `koszt_szkieletu` w czasie
  prawie liniowym od n + m (plus sortowanie). Dla danych maksymalnych każda funkcja poniżej ok. 1 s w Pythonie.
  Wybieranie najbliższego serwera przeglądem wszystkich serwerów albo liczenie części sieci od nowa po każdej
  awarii nie zmieści się w limitach.
- **Pamięć:** O(n + m) dodatkowej pamięci (żadnych macierzy n × n).
- Program nie może się wywrócić na łańcuchu 50 000 serwerów (limit głębokości rekursji w Pythonie).

Testy ukryte porównują wyniki z prostymi wersjami wzorcowymi (wszystkie pary odległości, liczenie części
po każdej awarii od nowa, przegląd wszystkich podzbiorów łączy) na małych losowych sieciach, sprawdzają, że
zwrócona trasa jest prawdziwa i ma podane opóźnienie, przypadki brzegowe (wielokrotne łącza, duże sumy, łańcuch)
oraz czas i szczyt pamięci.

## Jak pracować

```bash
learn task get p06-siec-serwerow
learn task test p06-siec-serwerow
learn task submit p06-siec-serwerow
```
