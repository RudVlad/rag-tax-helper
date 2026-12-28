"""Sprawdza zapisany plik `data/fragments.jsonl`, który krok 2 zamieni na bazę."""

import json

from ai.ingestion.build_fragments import FRAGMENTS_FILE, lost_articles
from ai.ingestion.pdf_text import Line
from ai.rag.retrieval import Fragment


def test_saved_fragments_fit_the_fragment_model():
    lines = FRAGMENTS_FILE.read_text(encoding="utf-8").splitlines()
    fragments = [Fragment(**json.loads(line), score=0) for line in lines]
    by_id = {fragment.doc_id: fragment for fragment in fragments}

    assert len(by_id) == len(fragments)
    assert all(fragment.text.strip() for fragment in fragments)
    assert {fragment.tax_year for fragment in fragments} == {2025, 2026}
    # Skala podatkowa jest w tabeli, którą najłatwiej zepsuć.
    assert "| – | 120 000 | 12 % minus" in by_id["ustawa-pit-art-27-ust-1"].text


def test_lost_article_is_detected():
    lines = [Line(1, 82, "Art. 1. Treść."), Line(1, 82, "Art. 22ł. 1. Treść.")]

    assert lost_articles(lines, [], ["art. 1"]) == {"22ł"}
