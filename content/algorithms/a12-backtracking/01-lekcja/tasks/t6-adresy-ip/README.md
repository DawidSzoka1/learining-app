# Odtwórz adresy IP

Z logu zniknęły kropki w adresach IPv4 i zostały same cyfry. Zwróć wszystkie poprawne adresy, które mogły
dać ten ciąg cyfr. Adres powstaje przez wstawienie dokładnie trzech kropek, tak żeby powstały cztery części.
Każda część:
- ma od 1 do 3 cyfr,
- jest liczbą od 0 do 255,
- nie zaczyna się od zera, chyba że jest samym `"0"` (`"01"` i `"00"` są niepoprawne).

Cyfr nie wolno przestawiać, dodawać ani pomijać. Kolejność adresów w wyniku jest dowolna.
- `"25525511135"` → `["255.255.11.135", "255.255.111.35"]`
- `"0000"` → `["0.0.0.0"]`
- `"10001"` → `["10.0.0.1"]`
- `"123"` → `[]`

Zasady: pusty tekst → `[]`. Za krótki albo za długi ciąg cyfr → `[]`.
