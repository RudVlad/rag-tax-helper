# Raport z pracy z agentami AI

Opisujemy, jakich narzędzi używaliśmy, do czego, co zadziałało, co nie i co poprawialiśmy ręcznie. Wpis dodajemy po każdym kroku. Za każdą linię kodu odpowiadają autorzy.

## Narzędzia

| Osoba | Narzędzie | Do czego |
|---|---|---|
| A (dane, RAG, ewaluacja) | Claude Code w aplikacji desktopowej, model Claude Opus 5.6 | szkielet projektu, konfiguracja, testy |
| B (API, interfejs, agenci) | do uzupełnienia | do uzupełnienia |

## Konfiguracja

- `CLAUDE.md`: polecenia, zasady i pułapki, których nie widać w kodzie.
- `.claude/settings.json`: zakaz czytania `.env` oraz hook, który po każdej edycji pliku `.py` uruchamia Ruffa. Hook nie obejmuje plików zmienianych poleceniami w terminalu; te sprawdza `pre-commit`.
- Zakaz czytania `.env` obejmuje narzędzia plikowe Claude i proste polecenia, np. `cat .env`. Nie zatrzyma skryptu, który sam otworzy ten plik.

## Krok 0: szkielet projektu (26.12.2026)

**Jak pracowaliśmy.** Agent przeczytał plan projektu, pokazał listę plików i zaczął pisać dopiero po zgodzie osoby A. Format konfiguracji sprawdził w dokumentacji Claude Code, a wersje pakietów w PyPI.

**Co powstało.** Struktura katalogów, `pyproject.toml`, zaślepka `search()` z testami, `pre-commit`, GitHub Actions, konfiguracja Claude Code i dokumentacja. Pliki napisał agent.

**Co zadziałało.**
- Instalacja w czystym środowisku, testy i linter przechodzą na Windows 11.
- Próba odczytu `.env` z fikcyjnym kluczem została zablokowana.
- Gitleaks wykrył w osobnym repozytorium testowym wygenerowany ciąg w formacie klucza OpenAI.

- Hook po edycji pliku z błędem sformatował go i przekazał agentowi komunikat Ruffa.

**Co nie zadziałało od razu.**
- Hook Ruffa działał uruchomiony ręcznie, ale w sesji Claude Code nie startował i nie zgłaszał błędu. Pomogła zmiana sposobu wywołania w `.claude/settings.json` (przez powłokę zamiast bezpośrednio). Prawdopodobna przyczyna: Windows znajdował inny, niedziałający `python.exe`.
- Pierwsza wersja README kazała aktywować środowisko skryptem `Activate.ps1`, który domyślne ustawienia Windows blokują. Teraz polecenia nie wymagają aktywacji.
- Pierwsze uruchomienie `pre-commit` zakończyło się błędem, bo początkowy `README.md` nie miał znaku końca linii. Hook sam to poprawił.

**Czego jeszcze nie sprawdziliśmy.**
- GitHub Actions: workflow nie był jeszcze uruchomiony, bo gałąź nie jest na GitHubie.
- Gitleaks działa tylko przy commicie na komputerze autora, po `pre-commit install`. W CI nie znajdzie klucza, bo sprawdza pliki przygotowane do commita, a tam ich nie ma.

**Poprawki ręczne autorów.** Na razie brak. Uzupełnimy po przeglądzie kodu.

## Frontend: czat w Streamlit (29.12.2026)

Claude Code w VS Code (model Claude Opus 5.6) napisał czat, klienta `POST /chat` i testy według planu projektu. Sprawdziliśmy go testami oraz w przeglądarce z tymczasowym, zmyślonym backendem, którego nie ma w repozytorium; z prawdziwym backendem nie był jeszcze sprawdzony. Nie udało się od razu: Ruff zgłosił za długą linię, a Streamlit domyślnie udostępniał czat w sieci lokalnej, więc ograniczyliśmy go do `localhost`.

## Graf rozmowy: szkielet (29.12.2026)

Claude Code w VS Code (model Claude Opus 5.6) pomógł osobie B napisać `ai/graph.py` i testy według jej diagramu: router, przejście do PIT-37 za zgodą i pytania w trakcie wypełniania bez utraty danych. Router to osobne zapytanie do modelu, który wybiera jedną z ustalonych wartości; testy podstawiają zamiast niego proste reguły, a z prawdziwym modelem jeszcze go nie sprawdziliśmy. Agenci RAG i PIT-37 to zaślepki w osobnych plikach. Gdy router się pomyli, agent może raz w turze przekazać wiadomość drugiemu, a kolejna próba kończy się dopytaniem użytkownika. Zrezygnowaliśmy z `interrupt` do pytania o zgodę, bo następna wiadomość użytkownika omijałaby router.

## Agent PIT-37: zbieranie danych (1.01.2027)

Claude Code w VS Code (model Claude Opus 5.6) pomógł osobie B zaprojektować agenta PIT-37 jako podgraf LangGraph, który wyciąga dane z wiadomości, pyta o brakujące i prosi o ich potwierdzenie. Claude napisał wyciąganie danych z testami oraz podpiął zaślepki narzędzi; ich definicje napisze osoba B. Agenta nie sprawdziliśmy jeszcze z prawdziwym modelem.
