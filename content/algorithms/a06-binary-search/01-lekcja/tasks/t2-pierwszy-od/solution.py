"""Rozwiązanie wzorcowe: Logi od danej chwili."""


def pierwszy_od(czasy, t):
    # Szablon "pierwszy prawdziwy" z warunkiem czasy[i] >= t, przedział [lewo, prawo).
    # Czas O(log n), pamięć O(1).
    lewo, prawo = 0, len(czasy)
    while lewo < prawo:
        srodek = (lewo + prawo) // 2
        if czasy[srodek] >= t:
            prawo = srodek
        else:
            lewo = srodek + 1
    return lewo
