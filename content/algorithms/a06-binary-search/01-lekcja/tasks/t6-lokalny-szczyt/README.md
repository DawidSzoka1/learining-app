# Lokalny szczyt

Masz listę odczytów obciążenia. **Lokalny szczyt** to pozycja, na której wartość jest ściśle większa od
sąsiadów. Pierwszy i ostatni element mają tylko jednego sąsiada, a brakującego sąsiada traktuj jak minus
nieskończoność. Zwróć indeks dowolnego lokalnego szczytu. Lista **nie jest** posortowana.
- `[1, 3, 2]` → `1`
- `[1, 2, 3, 4]` → `3`
- `[5, 1, 4, 2]` → `0` albo `2` (oba są poprawne)

Zasady: lista jest niepusta. Sąsiednie wartości są zawsze różne. Jeden element to szczyt: `[7]` → `0`.
Test akceptuje każdy poprawny szczyt.

Wymagana złożoność: O(log n) czasu.
