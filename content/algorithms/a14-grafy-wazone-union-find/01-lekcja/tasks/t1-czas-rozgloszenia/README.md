# Czas rozgłoszenia

W sieci jest `n` serwerów o numerach od `0` do `n − 1`. `lacza` to lista krotek `(a, b, w)`: wiadomość
wysłana z `a` dociera do `b` po `w` milisekundach (`w >= 0`). Łącza są **jednokierunkowe**, między tą samą
parą może być kilka łączy. Serwer `zrodlo` wysyła wiadomość w chwili 0, a każdy serwer od razu po jej
otrzymaniu przekazuje ją dalej wszystkimi swoimi łączami.

Zwróć chwilę, w której wiadomość ma już każdy serwer. Jeśli jakiś serwer nigdy jej nie dostanie, zwróć `-1`.
Nie zmieniaj listy wejściowej.
- `n = 4`, `[(0, 1, 5), (0, 2, 1), (2, 1, 2), (1, 3, 1)]`, `zrodlo = 0` → `4`
  (do serwera 1 szybciej jest przez 2: 1 + 2 = 3, a potem jeszcze 1 ms do serwera 3)
- `n = 3`, `[(0, 1, 4)]`, `zrodlo = 0` → `-1` (serwer 2 jest odcięty)
- `n = 2`, `[(0, 1, 4)]`, `zrodlo = 1` → `-1` (łącze działa tylko w jedną stronę)
- `n = 1`, `[]`, `zrodlo = 0` → `0`

Docelowo O((V + E) log V) czasu, gdzie V to liczba serwerów, a E liczba łączy.
