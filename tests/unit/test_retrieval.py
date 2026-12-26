from ai.rag.retrieval import Fragment, search


def test_search_returns_fragments_with_agreed_fields():
    results = search("Czy przysługuje mi ulga na dziecko?")

    assert results
    assert all(isinstance(result, Fragment) for result in results)
    assert set(Fragment.model_fields) == {
        "doc_id",
        "text",
        "title",
        "url",
        "article",
        "tax_year",
        "score",
    }


def test_results_are_sorted_from_best_match():
    scores = [result.score for result in search("ulga")]

    assert scores == sorted(scores, reverse=True)


def test_k_limits_number_of_results():
    all_results = search("ulga")

    assert search("ulga", k=2) == all_results[:2]


def test_search_returns_only_requested_tax_year():
    assert all(result.tax_year == 2026 for result in search("ulga", tax_year=2026))
    assert search("ulga", tax_year=2025) == []


def test_doc_ids_are_unique():
    doc_ids = [result.doc_id for result in search("ulga")]

    assert len(doc_ids) == len(set(doc_ids))


def test_stub_data_is_clearly_marked_as_fake():
    # Usuń ten test razem z zaślepką.
    for result in search("ulga"):
        assert result.doc_id.startswith("test-")
        assert result.text.startswith("[DANE TESTOWE]")
        assert result.title.startswith("[DANE TESTOWE]")
        assert result.url.startswith("https://example.invalid/")
