# rag-tax-helper

Chatbot o polskim podatku PIT. Odpowiada wyłącznie na podstawie oficjalnych źródeł i podaje cytowania, a osobny agent pomaga policzyć i wypełnić PIT-37. Podatek liczy kod w Pythonie, nie model językowy.

Projekt zaliczeniowy z przedmiotu TEG. Bot nie udziela porad podatkowych.

## Stan projektu

Gotowy jest szkielet repozytorium i zaślepka wyszukiwania `search()`, która zwraca **zmyślone dane testowe**, oraz czat w Streamlit. Czat czeka na backend, więc na razie na każde pytanie pokazuje komunikat o braku połączenia. API, agenci i prawdziwe wyszukiwanie powstaną w kolejnych krokach.

## Technologie

Python 3.12, LangGraph, FastAPI, Streamlit, Chroma, Langfuse, OpenAI (`gpt-6-luna`, `text-embedding-3-small`). Wyszukiwanie BM25 dodamy później.

## Uruchomienie

Potrzebny jest Python 3.12. Polecenia dla Windows (PowerShell), w katalogu repozytorium:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\pre-commit install
Copy-Item .env.example .env
```

Na Linuksie i macOS zamiast `.venv\Scripts\` wpisz `.venv/bin/`, a plik skopiuj przez `cp .env.example .env`. Aktywacja środowiska nie jest potrzebna.

Klucze wpisz do `.env`. Ten plik nie trafia do repozytorium. Testy i zaślepka działają bez kluczy.

Czat uruchomisz poleceniem:

```powershell
.venv\Scripts\python -m streamlit run frontend/app.py
```

Otworzy się pod adresem `http://localhost:8501`. Backendu szuka pod `http://localhost:8000`; inny adres ustawisz w `.env` jako `BACKEND_URL`. Frontend wysyła `POST /chat` z polami `session_id` i `message`, a oczekuje `answer`, `sources` (`title`, `url`, `tax_year`) i `mode` (`general` albo `pit37`).

## Testy i linter

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\pre-commit run --all-files
```

## Wyszukiwanie

```python
from ai.rag.retrieval import search

for fragment in search("Czy przysługuje mi ulga na dziecko?", tax_year=2026, k=3):
    print(fragment.doc_id, fragment.article, fragment.score)
```

Zaślepka ignoruje treść pytania. Dla roku innego niż 2026 zwraca pustą listę. Format `Fragment` i sygnatura `search()` to propozycja do zatwierdzenia przez cały zespół.

## Struktura

| Katalog | Zawartość |
|---|---|
| `ai/` | RAG, agenci, prompty; obecnie `ai/rag/retrieval.py` |
| `backend/` | API w FastAPI |
| `frontend/` | czat w Streamlit |
| `data/sources/` | dokumenty źródłowe |
| `data/index/` | baza wektorowa Chroma |
| `eval/` | pytania testowe i wyniki ewaluacji |
| `docs/` | architektura i ograniczenia |
| `tests/` | testy `unit`, `integration`, `e2e` |
| `.claude/` | konfiguracja Claude Code |

Sposób pracy z agentami AI opisuje [AGENTS_REPORT.md](AGENTS_REPORT.md).
