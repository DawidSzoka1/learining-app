# Porządkowanie ścieżki

Ścieżka z adresu URL może zawierać śmieci. Zwróć jej uproszczoną postać według reguł:
- kilka ukośników pod rząd liczy się jak jeden,
- segment `.` oznacza „ten sam katalog” i znika,
- segment `..` oznacza „katalog wyżej” i usuwa poprzedni segment,
- wynik zaczyna się od `/`, segmenty są rozdzielone jednym `/`, na końcu nie ma `/`.

Przykłady:
- `"/api/v1/../users/./42/"` → `"/api/users/42"`
- `"//a///b"` → `"/a/b"`
- `"/../"` → `"/"`

Zasady: wejście zawsze zaczyna się od `/`. `..` w katalogu głównym nic nie robi. Tylko segment złożony
dokładnie z `.` albo `..` jest specjalny. `...` albo `b.txt` to zwykłe nazwy: `"/a/...//b.txt"` →
`"/a/.../b.txt"`.
