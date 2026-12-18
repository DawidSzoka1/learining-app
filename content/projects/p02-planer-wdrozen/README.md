# Planer wdrożeń z zależnościami

Firma wdraża nową wersję platformy złożonej z wielu usług (mikroserwisów). Niektóre usługi zależą od innych:
baza konfiguracji musi być gotowa przed usługą logowania, a logowanie przed bramką API. Wdrożenia wykonują
workerzy CI, a każdy worker w danej chwili wdraża jedną usługę. Napisz planer, który ustala kolejność,
liczy czas całego wdrożenia i wskazuje błędną konfigurację, czyli zależności zapętlone w koło.

## Dane

- `n`: liczba usług, mają numery `0, 1, ..., n - 1`,
- `czasy`: lista długości `n`, `czasy[v]` to czas wdrożenia usługi `v` w minutach (liczba całkowita),
- `zaleznosci`: lista par `(a, b)`, `a != b`: wdrożenie `a` musi się **skończyć**, zanim **zacznie się** `b`.
  Ta sama para może wystąpić kilka razy.

Usługa jest **gotowa** w chwili `t`, gdy wszystkie usługi, od których zależy, skończyły się najpóźniej w chwili `t`.
Wdrożenie usługi `v` rozpoczęte w chwili `s` kończy się w chwili `s + czasy[v]`.

## Operacje

```python
def kolejnosc(n, zaleznosci) -> list[int] | None
```
Zwraca kolejność wdrażania pojedynczo (każda usługa po wszystkich, od których zależy). Spośród wszystkich
poprawnych kolejności zwraca **leksykograficznie najmniejszą**. Gdy żadna kolejność nie istnieje, zwraca `None`.

```python
def czas_minimalny(n, czasy, zaleznosci) -> int | None
```
Najkrótszy czas wdrożenia wszystkich usług, gdy workerów jest dowolnie dużo (każda usługa rusza w chwili,
gdy jest gotowa). `None`, gdy zależności są zapętlone.

```python
def harmonogram(n, czasy, zaleznosci, workery) -> list[int] | None
```
Symulacja z `workery` workerami. Zwraca listę `start`, gdzie `start[v]` to chwila rozpoczęcia wdrożenia `v`.
Reguła przydziału (deterministyczna):

1. W chwili 0 wszyscy workerzy są wolni.
2. W każdej chwili `t` najpierw kończą się **wszystkie** wdrożenia z końcem w `t` (ich workerzy są wolni,
   a zależne usługi mogą stać się gotowe), a potem każdy wolny worker bierze gotową, jeszcze niewdrożoną usługę
   o **najmniejszym numerze**, dopóki są wolni workerzy i gotowe usługi.
3. Workerzy nie czekają celowo: jeśli w chwili `t` jest wolny worker i gotowa usługa, wdrożenie rusza w `t`.

`None`, gdy zależności są zapętlone.

```python
def znajdz_cykl(n, zaleznosci) -> list[int] | None
```
Gdy zależności są zapętlone, zwraca listę różnych usług `[v0, v1, ..., vk-1]`, `k >= 2`, taką że w `zaleznosci`
są pary `(v0, v1), (v1, v2), ..., (vk-1, v0)`. Dowolny taki cykl jest poprawny. Gdy cyklu nie ma, zwraca `None`.

## Przykład

```python
czasy = [3, 2, 4, 1, 2, 5]
zal = [(4, 0), (1, 0), (1, 2), (0, 3), (2, 3), (2, 5)]

kolejnosc(6, zal)              # [1, 2, 4, 0, 3, 5]
czas_minimalny(6, czasy, zal)  # 11   (1 i 4: 0–2, 0: 2–5, 2: 2–6, 3: 6–7, 5: 6–11)
harmonogram(6, czasy, zal, 1)  # [8, 0, 2, 11, 6, 12]
harmonogram(6, czasy, zal, 2)  # [2, 0, 2, 6, 0, 6]
znajdz_cykl(6, zal)            # None
znajdz_cykl(4, [(0, 1), (1, 2), (2, 0), (3, 0)])   # np. [0, 1, 2] albo [1, 2, 0]
kolejnosc(3, [(0, 1), (1, 2), (2, 0)])             # None
```

Przy jednym workerze: w chwili 0 gotowe są 1 i 4, więc rusza 1 (0–2). W chwili 2 gotowe są 2 i 4 (usługa 0 czeka
jeszcze na 4), rusza 2 (2–6). W chwili 6 gotowe są 4 i 5, rusza 4 (6–8). Potem 0 (8–11), 3 (11–12), 5 (12–17).

## Ograniczenia

| wielkość | zakres |
|---|---|
| liczba usług `n` | 1 ≤ n ≤ 100 000 |
| liczba zależności `m` | 0 ≤ m ≤ 200 000 |
| `czasy[v]` | 1 ≤ czasy[v] ≤ 10 000 |
| `workery` | 1 ≤ workery ≤ 100 000 |

Zależności mogą tworzyć długie łańcuchy (nawet 100 000 usług jedna po drugiej).

## Wymagania

- **Czas:** każda funkcja w O((n + m) log n) lub lepiej; na danych maksymalnych poniżej ok. 1 s w Pythonie.
  Rozwiązania, które przy każdym kroku przeglądają wszystkie usługi albo wszystkie zależności, nie zmieszczą się
  w limitach.
- **Pamięć:** O(n + m) dodatkowej pamięci (żadnych tablic n × n).
- Program nie może się wywrócić na łańcuchu 100 000 usług (pamiętaj o limicie głębokości rekursji w Pythonie).

Testy ukryte porównują wyniki z prostą wersją wzorcową (symulacja minuta po minucie) na losowych grafach,
sprawdzają przypadki brzegowe, długi łańcuch oraz czas i szczyt pamięci.

## Jak pracować

```bash
learn task get p02-planer-wdrozen
learn task test p02-planer-wdrozen
learn task submit p02-planer-wdrozen
```
