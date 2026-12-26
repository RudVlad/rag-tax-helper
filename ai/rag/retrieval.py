"""Wyszukiwanie fragmentów przepisów.

UWAGA: to jest zaślepka. Zwraca zmyślone dane testowe i nie czyta treści pytania.
Prawdziwe wyszukiwanie zastąpi ją bez zmiany modelu `Fragment` i sygnatury `search()`.
"""

from pydantic import BaseModel


class Fragment(BaseModel):
    """Jeden fragment źródła razem z danymi potrzebnymi do cytowania."""

    doc_id: str  # np. "ustawa-pit-art-27-ust-1"
    text: str
    title: str
    url: str
    article: str | None  # None, gdy źródło nie ma artykułów, np. broszura
    tax_year: int
    score: float  # wyższy wynik = trafniejszy fragment


# Domena .invalid jest zarezerwowana i nigdy nie działa, więc nikt nie weźmie jej za źródło.
_TEST_FRAGMENTS = [
    Fragment(
        doc_id="test-ustawa-art-1-ust-1",
        text="[DANE TESTOWE] Podatnik, który opiekuje się smokiem, może odliczyć 111 zł.",
        title="[DANE TESTOWE] Zmyślona ustawa o smokach",
        url="https://example.invalid/ustawa-o-smokach#art-1",
        article="art. 1 ust. 1",
        tax_year=2026,
        score=0.9,
    ),
    Fragment(
        doc_id="test-ustawa-art-2-ust-1",
        text="[DANE TESTOWE] Odliczenie na smoka nie przysługuje, jeżeli smok zieje ogniem.",
        title="[DANE TESTOWE] Zmyślona ustawa o smokach",
        url="https://example.invalid/ustawa-o-smokach#art-2",
        article="art. 2 ust. 1",
        tax_year=2026,
        score=0.7,
    ),
    Fragment(
        doc_id="test-broszura-smok-1",
        text="[DANE TESTOWE] Liczbę smoków wpisz w polu 999 formularza SMOK-1.",
        title="[DANE TESTOWE] Zmyślona broszura do formularza SMOK-1",
        url="https://example.invalid/broszura-smok-1",
        article=None,
        tax_year=2026,
        score=0.5,
    ),
    Fragment(
        doc_id="test-ustawa-art-3-ust-2",
        text="[DANE TESTOWE] Zeznanie o smokach składa się do 31 lutego.",
        title="[DANE TESTOWE] Zmyślona ustawa o smokach",
        url="https://example.invalid/ustawa-o-smokach#art-3",
        article="art. 3 ust. 2",
        tax_year=2026,
        score=0.3,
    ),
]


def search(query: str, tax_year: int = 2026, k: int = 5) -> list[Fragment]:
    """Zwraca najwyżej `k` fragmentów dla danego roku, od najtrafniejszego.

    Zaślepka ignoruje `query`. Dla roku innego niż 2026 zwraca pustą listę, więc można na niej
    sprawdzić zachowanie bota, gdy w źródłach nie ma odpowiedzi.
    """
    matching = [fragment for fragment in _TEST_FRAGMENTS if fragment.tax_year == tax_year]
    return sorted(matching, key=lambda fragment: fragment.score, reverse=True)[:k]
