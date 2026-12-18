# Od której ładowarki zacząć

Samochód elektryczny jeździ po trasie w kółko. Na trasie jest `n` ładowarek o numerach od `0` do `n − 1`.
Na ładowarce `i` dostajesz `energia[i]` jednostek energii, a przejazd z ładowarki `i` do następnej
(`(i + 1) % n`) zużywa `koszt[i]` jednostek. Zaczynasz z pustą baterią na wybranej ładowarce, ładujesz się
i ruszasz dalej. Bateria mieści dowolnie dużo, ale jej stan nie może spaść poniżej zera w trakcie przejazdu.

Zwróć **najmniejszy** numer ładowarki, z której da się przejechać całe okrążenie i wrócić do niej.
Jeśli nie da się z żadnej, zwróć `-1`. Obie listy mają tę samą długość `n >= 1` i liczby całkowite `>= 0`.
Nie zmieniaj list.
- `energia = [1, 2, 3, 4, 5]`, `koszt = [3, 4, 5, 1, 2]` → `3`
- `energia = [2, 3, 4]`, `koszt = [3, 4, 3]` → `-1` (łącznie 9 energii na 10 jednostek drogi)
- `energia = [5]`, `koszt = [5]` → `0`
- `energia = [1, 1]`, `koszt = [1, 1]` → `0` (da się z obu, zwracasz mniejszy numer)

Docelowo O(n) czasu i O(1) dodatkowej pamięci. Sprawdzanie każdej ładowarki jako startu to O(n²).
