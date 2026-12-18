# Dzielenie tekstu na kawałki z nakładką

Tak przygotowuje się dokumenty dla modeli językowych (chunking w RAG). Podziel listę `tokeny` na kawałki
o długości `rozmiar`, przy czym każdy kolejny kawałek zaczyna się `rozmiar − nakladka` pozycji dalej. Ostatni
kawałek może być krótszy. Kończysz, gdy kawałek sięgnął końca listy.
- `[1,2,3,4,5,6,7]`, rozmiar 3, nakładka 1 → `[[1,2,3],[3,4,5],[5,6,7]]`
- `[1,2,3,4,5,6]`, rozmiar 3, nakładka 1 → `[[1,2,3],[3,4,5],[5,6]]`
- `[1,2]`, rozmiar 3, nakładka 1 → `[[1,2]]`

Zasady: pusta lista → `[]`. Zawsze `rozmiar > nakladka ≥ 0`.
