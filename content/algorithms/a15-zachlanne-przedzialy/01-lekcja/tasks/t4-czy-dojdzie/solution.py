"""Rozwiązanie wzorcowe: Czy dojdziesz do końca."""


def czy_dojdzie(skoki):
    # Zachłannie trzymam najdalsze pole, do którego da się dojść. Każde pole do tego miejsca jest
    # osiągalne (skok może być krótszy niż maksymalny). Jeśli pole i leży za zasięgiem, utknąłem.
    # Czas O(n), pamięć O(1).
    zasieg = 0
    ostatnie = len(skoki) - 1
    for i, s in enumerate(skoki):
        if i > zasieg:
            return False
        if i + s > zasieg:
            zasieg = i + s
            if zasieg >= ostatnie:
                return True
    return True
