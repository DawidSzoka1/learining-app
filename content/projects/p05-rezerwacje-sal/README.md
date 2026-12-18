# Rezerwacje sal

Uczelnia przenosi rezerwacje sal z arkusza do prostego systemu. Dział planowania chce wiedzieć, ile sal
naprawdę potrzeba na wszystkie zajęcia, dostać automatyczny przydział sal, znaleźć wolne okna na dodatkowe
konsultacje, a dla pojedynczej sali obsługiwać rezerwacje na bieżąco. Spotkań są dziesiątki tysięcy, więc
każda operacja ma działać szybko.

## Dane

Spotkanie to para liczb całkowitych `(start, koniec)`, `start < koniec`, oznaczająca przedział **półotwarty**
`[start, koniec)`: spotkanie `(9, 10)` nie koliduje ze spotkaniem `(10, 11)`. Czasy to np. minuty od początku
semestru. Funkcje nie mogą zmieniać list wejściowych.

## Operacje

```python
def minimalna_liczba_sal(spotkania) -> int
```
Najmniejsza liczba sal, w których da się przeprowadzić wszystkie spotkania (w jednej sali spotkania nie mogą
się nakładać). Pusta lista → `0`.

```python
def przydziel_sale(spotkania) -> list[int]
```
Przydział sal według reguły: spotkania rozpatrujemy w kolejności rosnącego `start` (przy równym `start` – w kolejności
na liście wejściowej). Sala jest wolna dla spotkania, jeśli ostatnie spotkanie przydzielone do niej kończy się
najpóźniej w chwili `start`. Spotkanie dostaje **wolną salę o najmniejszym numerze**, a gdy żadnej nie ma,
nową salę o kolejnym numerze (`0, 1, 2, ...`). Zwraca listę numerów sal w kolejności spotkań na wejściu.

```python
def wolne_okna(spotkania, od, do, min_dlugosc) -> list[tuple[int, int]]
```
Wszystkie maksymalne przedziały `[a, b)` zawarte w `[od, do)`, w których nie trwa żadne spotkanie (w żadnej sali),
o długości `b - a >= min_dlugosc`, posortowane rosnąco. „Maksymalne” znaczy: nie da się ich wydłużyć
w obrębie `[od, do)`.

```python
class Kalendarz:            # rezerwacje jednej sali, na bieżąco
    def __init__(self) -> None
    def rezerwuj(self, start, koniec) -> bool
    def anuluj(self, start) -> bool
    def ile_kolizji(self, od, do) -> int
```
- `rezerwuj` dodaje rezerwację `[start, koniec)`, jeśli nie nakłada się na żadną istniejącą, i zwraca `True`;
  w przeciwnym razie nic nie zmienia i zwraca `False`.
- `anuluj(start)` usuwa rezerwację zaczynającą się w `start` (`True`) albo zwraca `False`, gdy takiej nie ma.
- `ile_kolizji(od, do)` (`od < do`) zwraca liczbę rezerwacji mających wspólną część z `[od, do)`.

## Przykład

```python
sp = [(9, 10), (9, 12), (10, 11), (10, 12), (11, 13), (12, 14), (13, 15)]
minimalna_liczba_sal(sp)         # 3   (o 11 trwają (9, 12), (10, 12), (11, 13))
przydziel_sale(sp)               # [0, 1, 0, 2, 0, 1, 0]
wolne_okna(sp, 8, 18, 1)         # [(8, 9), (15, 18)]
wolne_okna(sp, 8, 18, 2)         # [(15, 18)]
przydziel_sale([(5, 6), (1, 9)]) # [1, 0]   (najpierw rozpatrujemy (1, 9))

k = Kalendarz()
k.rezerwuj(10, 12)   # True
k.rezerwuj(12, 13)   # True   (styk końcami to nie kolizja)
k.rezerwuj(11, 13)   # False
k.rezerwuj(8, 10)    # True
k.ile_kolizji(9, 12) # 2      ((8, 10) i (10, 12); (12, 13) zaczyna się dokładnie w 12)
k.anuluj(10)         # True
k.anuluj(10)         # False
```

Przydział w przykładzie: (9,10)→0, (9,12)→1, (10,11)→0, (10,12)→2 (sale 0 i 1 zajęte), (11,13)→0,
(12,14)→1 (wolne 1 i 2, bierzemy mniejszy numer), (13,15)→0.

## Ograniczenia

| wielkość | zakres |
|---|---|
| liczba spotkań `n` | 0 ≤ n ≤ 100 000 |
| czasy | 0 ≤ start < koniec ≤ 2 · 10^9 |
| `od`, `do` | -10^9 ≤ od < do ≤ 2 · 10^9, `min_dlugosc` ≥ 1 |
| operacje na `Kalendarz` | do 100 000, jednocześnie do 50 000 rezerwacji |

## Wymagania

- **Czas:** funkcje na listach w O(n log n); `ile_kolizji` w O(log n), `rezerwuj` i `anuluj` bez przeglądania wszystkich rezerwacji w Pythonie.
  Dla n = 100 000 każda funkcja poniżej ok. 0,5 s w Pythonie, 100 000 operacji na kalendarzu poniżej ok. 0,5 s.
  Porównywanie każdego spotkania z każdym albo przeglądanie wszystkich sal czy rezerwacji przy każdym kroku
  nie zmieści się w limitach (przy gęstym planie sal są tysiące).
- **Pamięć:** O(n) dodatkowej pamięci, **niezależnie od zakresu czasów** (żadnych tablic indeksowanych minutą).

Testy ukryte porównują wyniki z prostą wersją wzorcową (minuta po minucie) na losowych danych, sprawdzają, że
przydział nie ma kolizji i używa minimalnej liczby sal, przypadki brzegowe (styk końcami, zawieranie,
identyczne spotkania) oraz czas i szczyt pamięci.

## Jak pracować

```bash
learn task get p05-rezerwacje-sal
learn task test p05-rezerwacje-sal
learn task submit p05-rezerwacje-sal
```
