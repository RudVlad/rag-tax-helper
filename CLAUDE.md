# rag-tax-helper

Chatbot RAG o polskim PIT. Zakres: tylko PIT; obliczenia tylko dla PIT-37.

## Polecenia

Uruchamiaj z katalogu repozytorium, bez aktywacji środowiska (na Linuksie i macOS `.venv/bin/` zamiast `.venv/Scripts/`):

- Instalacja: `python -m venv .venv`, potem `.venv/Scripts/python -m pip install -e ".[dev]"`
- Testy: `.venv/Scripts/python -m pytest`
- Jeden test: `.venv/Scripts/python -m pytest tests/unit/test_retrieval.py::test_k_limits_number_of_results`
- Linter: `.venv/Scripts/ruff check .` i `.venv/Scripts/ruff format .`
- Odświeżenie danych: `.venv/Scripts/python -m ai.ingestion.download`, potem `.venv/Scripts/python -m ai.ingestion.build_fragments` (około minuty)
- Wszystko, co sprawdza CI poza testami: `.venv/Scripts/pre-commit run --all-files`

## Zasady

- Dokumentacja, komentarze i teksty bota po polsku. Nazwy w kodzie po angielsku, z wyjątkiem narzędzi agentów: `szukaj_w_przepisach`, `terminy`, `sprawdz_ulgi`, `kalkulator_podatku`.
- Kwoty podatku liczy Python, nigdy model. Przed obliczeniem bot prosi użytkownika o potwierdzenie danych.
- Odpowiedzi o przepisach tylko z fragmentów zwróconych przez `search()`, z cytowaniem. Brak fragmentów oznacza brak odpowiedzi, a nie zgadywanie.
- Pola `Fragment` i sygnatura `search()` łączą pracę obu osób. Nie zmieniaj ich bez zgody zespołu.
- Jedna gałąź i jeden PR na krok. Autorzy muszą umieć wyjaśnić każdą linię, więc wybieraj prosty kod.
- Po każdym kroku dopisz do `AGENTS_REPORT.md` 2-3 zdania, także o tym, co się nie udało.
- W repozytorium i testach tylko zmyślone dane osobowe. Repozytorium jest publiczne.

## Pułapki

- `search()` jest na razie zaślepką ze zmyślonymi danymi. Nie używaj jej wyników jako faktów o podatkach.
- `gpt-6-luna` w Chat Completions wywołuje narzędzia tylko z `reasoning_effort=none`. Agenci używają Responses API.
- `data/fragments.jsonl` powstaje ze skryptu, nie poprawiaj go ręcznie. Progi położenia i czcionek w `ai/ingestion/pdf_text.py` pasują do obecnych PDF; po pobraniu nowych porównaj fragmenty ze źródłem.
- Ustawa ma `tax_year=2026`, a broszura 2025, więc wyszukiwanie z domyślnym rokiem nie zwróci broszury. Znane braki danych: `docs/ograniczenia.md`.
- Wersję `chromadb` zmieniaj tylko razem z przebudową bazy w `data/index/`. Plików Chromy nie da się scalić, więc bazę commituje jedna osoba.
- Wersja Ruffa jest zapisana w `pyproject.toml` i `.pre-commit-config.yaml`. Zmieniaj obie naraz.
- `.env` jest zablokowany do odczytu. Nazwy zmiennych są w `.env.example`.
