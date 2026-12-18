# Największa grupa po każdym połączeniu

Komunikator ma `n` użytkowników o numerach od `0` do `n − 1`. Na początku nikt nikogo nie zna. `polaczenia`
to lista par `(a, b)` w kolejności zdarzeń: użytkownicy `a` i `b` dodają się do znajomych. **Grupa** to zbiór
użytkowników połączonych bezpośrednio albo przez wspólnych znajomych.

Zwróć listę, w której `i`-ty element to rozmiar największej grupy po pierwszych `i + 1` połączeniach.
Para może się powtórzyć, a użytkownik może „dodać” samego siebie (to nic nie zmienia). Nie zmieniaj listy
wejściowej.
- `n = 5`, `[(0, 1), (2, 3), (1, 0), (3, 1), (4, 4)]` → `[2, 2, 2, 4, 4]`
- `n = 3`, `[(0, 0)]` → `[1]`
- `n = 4`, `[]` → `[]`

Docelowo czas prawie liniowy względem `n + q`, gdzie q to liczba połączeń (każda operacja prawie O(1)).
Liczenie grup od nowa po każdym połączeniu jest za wolne.
