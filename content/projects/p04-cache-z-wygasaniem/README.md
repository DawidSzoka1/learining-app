# Cache z limitem pamięci i wygasaniem

Serwis z rekomendacjami trzyma w pamięci wyniki drogich zapytań do bazy. Pamięć serwera jest ograniczona, więc
cache ma limit **bajtów** (a nie liczby wpisów), a część wpisów ma czas życia (TTL), po którym są nieaktualne.
Gdy brakuje miejsca, wylatują wpisy **najdawniej używane**. Napisz klasę cache, której każda operacja działa
w stałym czasie średnio, niezależnie od liczby wpisów.

## Operacje

```python
class Cache:
    def __init__(self, pojemnosc: int) -> None
    def put(self, klucz: str, wartosc, rozmiar: int, teraz: int, ttl: int | None = None) -> bool
    def get(self, klucz: str, teraz: int)            # wartość albo None
    def usun(self, klucz: str, teraz: int) -> bool
    def zajete(self, teraz: int) -> int
    def liczba(self, teraz: int) -> int
```

Każda operacja dostaje bieżący czas `teraz`; kolejne wywołania mają `teraz` **niemalejące**.

Zasady:

1. **Wygasanie.** Wpis zapisany w chwili `t` z `ttl` jest żywy w chwilach `teraz < t + ttl` (od chwili `t + ttl`
   już nie istnieje). Wpis z `ttl=None` nie wygasa. Na początku każdej operacji wszystkie wpisy, które wygasły,
   znikają z cache (nie zajmują miejsca i nie da się ich odczytać).
2. **Użycie.** Wpis jest „użyty”, gdy zostaje zapisany przez `put` albo odczytany przez udane `get`.
   `get` nie zmienia terminu wygaśnięcia.
3. **put.** Jeśli klucz już jest, stara wersja zostaje usunięta. Jeśli `rozmiar > pojemnosc`, nowy wpis nie jest
   zapisywany i `put` zwraca `False` (stara wersja i tak znika). W przeciwnym razie wpis jest zapisywany jako
   najświeżej użyty, a dopóki suma rozmiarów żywych wpisów przekracza `pojemnosc`, usuwany jest wpis
   **najdawniej użyty**. `put` zwraca `True`.
4. **get** zwraca wartość żywego wpisu (i oznacza go jako użyty) albo `None`. Wartości nigdy nie są `None`.
5. **usun** usuwa żywy wpis i zwraca `True`; gdy wpisu nie ma, zwraca `False`.
6. **zajete** zwraca sumę rozmiarów żywych wpisów, **liczba** ich liczbę.

## Przykład

```python
c = Cache(100)
c.put("a", "A", 40, 0)          # True
c.put("b", "B", 30, 1, ttl=5)   # True, b żyje w chwilach 1..5
c.put("c", "C", 20, 2)          # True, zajęte 90
c.get("a", 3)                   # "A"; od najdawniej użytego: b, c, a
c.put("d", "D", 25, 4)          # True; 115 > 100, więc wylatuje b
c.get("b", 4)                   # None
c.liczba(4), c.zajete(4)        # 3, 85
c.put("e", "E", 10, 5, ttl=2)   # True, e żyje w chwilach 5..6
c.zajete(6)                     # 95
c.zajete(7)                     # 85 (e wygasło)
c.put("a", "A2", 70, 8)         # True; stara wersja a znika (45), 45 + 70 = 115, wylatuje c
c.get("a", 8)                   # "A2"
c.put("x", "X", 101, 9)         # False: większy niż cały cache
c.usun("d", 9)                  # True
c.zajete(9)                     # 70
```

## Ograniczenia

| wielkość | zakres |
|---|---|
| liczba operacji `q` | 1 ≤ q ≤ 200 000 |
| liczba różnych kluczy | do 200 000 |
| `pojemnosc` | 1 ≤ pojemnosc ≤ 10^12 |
| `rozmiar` | 1 ≤ rozmiar ≤ 10^12 |
| `teraz` | 0 ≤ teraz ≤ 10^12, niemalejące |
| `ttl` | `None` albo 1 ≤ ttl ≤ 10^12 |

## Wymagania

- **Czas:** każda operacja O(1) średnio (dopuszczalne dodatkowe O(log n) na wpis, który wygasa lub ma TTL).
  200 000 operacji przy 100 000 wpisów poniżej ok. 1 s w Pythonie. Przeglądanie wszystkich wpisów przy
  operacji (szukanie najstarszego, sprawdzanie wygaśnięć, liczenie sumy) nie zmieści się w limicie.
- **Pamięć:** O(n), gdzie n to liczba **żywych** wpisów. Pamięć nie może rosnąć z liczbą operacji: po 60 000
  zapisów, z których żyje ok. 70 wpisów, struktura ma zajmować mniej niż 1,5 MB.

Testy ukryte porównują wyniki z prostą wersją wzorcową na losowych ciągach operacji, sprawdzają przypadki
brzegowe (nadpisywanie wpisów z TTL i bez, TTL = 1, wpis równy pojemności, duże liczby) oraz czas i pamięć.

## Jak pracować

```bash
learn task get p04-cache-z-wygasaniem
learn task test p04-cache-z-wygasaniem
learn task submit p04-cache-z-wygasaniem
```
