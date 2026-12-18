"""Rozwiązanie wzorcowe: Od której ładowarki zacząć."""


def start_trasy(energia, koszt):
    # Jeśli łącznej energii jest mniej niż łącznego kosztu, nie da się z żadnego startu. W przeciwnym razie
    # jadę od kandydata i sumuję bilans. Gdy bilans spadnie poniżej zera na odcinku od kandydata do i,
    # to żadna ładowarka z tego odcinka nie jest dobrym startem (startowałaby z bilansem nie lepszym),
    # więc nowym kandydatem jest i + 1. Kandydat, który przetrwa do końca, jest najmniejszym poprawnym
    # startem. Czas O(n), pamięć O(1).
    lacznie = 0
    bilans = 0
    kandydat = 0
    for i in range(len(energia)):
        roznica = energia[i] - koszt[i]
        lacznie += roznica
        bilans += roznica
        if bilans < 0:
            kandydat = i + 1
            bilans = 0
    return kandydat if lacznie >= 0 else -1
