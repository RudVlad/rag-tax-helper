# rag-tax-helper

Chatbot o polskim podatku PIT. Odpowiada wyłącznie na podstawie oficjalnych źródeł i podaje cytowania, a osobny agent pomaga policzyć i wypełnić PIT-37. Podatek liczy kod w Pythonie, nie model językowy.

Projekt zaliczeniowy z przedmiotu TEG. Bot nie udziela porad podatkowych.

## Stan projektu

Gotowy jest szkielet repozytorium, oficjalne źródła podzielone na fragmenty i zaślepka wyszukiwania `search()`, która zwraca **zmyślone dane testowe** i nie korzysta jeszcze z tych fragmentów. API, interfejs, agenci i prawdziwe wyszukiwanie powstaną w kolejnych krokach.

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

## Testy i linter

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\pre-commit run --all-files
```

## Dane

Źródła to ustawa o PIT z API Sejmu i broszura Ministerstwa Finansów do PIT-37 za 2025 rok. Pliki PDF i gotowe fragmenty są w repozytorium, więc tych poleceń potrzebujesz tylko do odświeżenia danych:

```powershell
.venv\Scripts\python -m ai.ingestion.download
.venv\Scripts\python -m ai.ingestion.build_fragments
```

Ustawę dzielimy na artykuły i ustępy, a ustępy dłuższe niż 2000 znaków także na punkty. Broszurę dzielimy według nagłówków. Dzięki temu każdy fragment jest pełną myślą, którą można dokładnie zacytować. Braki danych opisuje [docs/ograniczenia.md](docs/ograniczenia.md).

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
| `ai/` | RAG, agenci, prompty; obecnie `ai/rag/retrieval.py` i `ai/ingestion/` (pobieranie i podział źródeł) |
| `backend/` | API w FastAPI |
| `frontend/` | czat w Streamlit |
| `data/sources/` | dokumenty źródłowe i ich metadane |
| `data/fragments.jsonl` | fragmenty z metadanymi, z których powstanie baza |
| `data/index/` | baza wektorowa Chroma |
| `eval/` | pytania testowe i wyniki ewaluacji |
| `docs/` | architektura i ograniczenia |
| `tests/` | testy `unit`, `integration`, `e2e` |
| `.claude/` | konfiguracja Claude Code |

Sposób pracy z agentami AI opisuje [AGENTS_REPORT.md](AGENTS_REPORT.md).
