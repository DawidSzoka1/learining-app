"""Rozwiązanie wzorcowe: Czy nawiasy się zgadzają."""


def nawiasy_poprawne(tekst):
    # Stos otwartych nawiasów. Zamykający musi pasować do wierzchu stosu.
    # Czas O(n), pamięć O(n).
    para = {")": "(", "]": "[", "}": "{"}
    stos = []
    for znak in tekst:
        if znak in "([{":
            stos.append(znak)
        elif znak in para:
            if not stos or stos.pop() != para[znak]:
                return False
    return not stos
