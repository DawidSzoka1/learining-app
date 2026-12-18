# Wspólna część dwóch wersji

Narzędzie typu `diff` porównuje dwie wersje pliku. Każda wersja to lista linii (napisów). Zwróć długość
najdłuższego wspólnego podciągu obu list, czyli największą liczbę linii, które występują w obu wersjach
w tej samej kolejności. Linie nie muszą leżeć obok siebie. Funkcja ma też działać dla dwóch napisów
(wtedy elementami są znaki). Nie zmieniaj danych wejściowych.
- `dlugosc_wspolnej("abcde", "ace")` → `3` („ace”)
- `dlugosc_wspolnej(["import os", "x = 1", "print(x)"], ["x = 1", "y = 2", "print(x)"])` → `2`
- `dlugosc_wspolnej("abc", "def")` → `0`
- `dlugosc_wspolnej("", "abc")` → `0`

Docelowo O(n · m) czasu, gdzie n i m to długości wejść.
