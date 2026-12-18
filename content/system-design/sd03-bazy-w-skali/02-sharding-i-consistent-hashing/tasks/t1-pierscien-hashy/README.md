# Pierścień consistent hashing

Zaimplementuj klasę `Pierscien`, która przydziela klucze do węzłów (serwerów) metodą consistent hashing
z wirtualnymi węzłami.

Funkcja `pozycja(tekst)` jest gotowa w pliku startowym: zamienia tekst na liczbę od 0 do 2**32 − 1.
Używaj jej do wszystkich pozycji i nie zmieniaj jej.

Zasady:
- `Pierscien(repliki=100)` tworzy pusty pierścień.
- `dodaj(wezel)` umieszcza na pierścieniu `repliki` punktów tego węzła. Punkt numer `i`
  (od 0 do `repliki − 1`) ma pozycję `pozycja(f"{wezel}#{i}")`. Dodanie węzła, który już jest, nic nie zmienia.
- `usun(wezel)` usuwa wszystkie punkty węzła. Usunięcie węzła, którego nie ma, nic nie zmienia.
- `wezel_dla(klucz)` zwraca nazwę węzła, do którego należy pierwszy punkt o pozycji **większej lub równej**
  `pozycja(klucz)`. Jeśli takiego punktu nie ma, pierścień się zawija: wygrywa punkt o najmniejszej pozycji.
  Gdy dwa punkty mają tę samą pozycję, wygrywa węzeł o nazwie wcześniejszej alfabetycznie.
  Dla pustego pierścienia zwróć `None`.

Przykład dla `repliki=3` i węzłów `A`, `B`, `C`. Punkty na pierścieniu, rosnąco:

```
 567359856 C   1021159618 B   1148729633 A
1805599042 C   2393023122 A   3000737987 B
3493933261 C   3555415914 A   3715159417 B
```

- `wezel_dla("koszyk:77")`: pozycja 874652389, pierwszy punkt nie mniejszy to 1021159618, czyli `"B"`.
- `wezel_dla("user:4")`: pozycja 2377213884 → `"A"`.
- `wezel_dla("user:2")`: pozycja 4009813293 jest większa niż wszystkie punkty, więc zawinięcie → `"C"`.
- Po `usun("B")`: `"koszyk:77"` przechodzi do `"A"` (następny punkt na pierścieniu), a klucze, które
  nie należały do `B`, zostają tam, gdzie były.

Wymagana złożoność: `wezel_dla` w czasie O(log p), gdzie p to liczba punktów na pierścieniu.
Testy wywołują `wezel_dla` dziesiątki tysięcy razy na pierścieniu z dziesiątkami tysięcy punktów.
