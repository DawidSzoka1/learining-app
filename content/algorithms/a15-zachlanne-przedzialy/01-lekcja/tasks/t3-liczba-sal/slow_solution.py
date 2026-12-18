"""Wolne rozwiązanie: dla początku każdego spotkania liczy wszystkie spotkania trwające w tej chwili, O(n²)."""


def ile_sal(spotkania):
    najwiecej = 0
    for p, _ in spotkania:
        trwa = 0
        for a, b in spotkania:
            if a <= p < b:
                trwa += 1
        if trwa > najwiecej:
            najwiecej = trwa
    return najwiecej
