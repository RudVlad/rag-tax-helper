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

## Krok 1: źródła i podział na fragmenty (26.12.2026)

**Jak pracowaliśmy.** Agent najpierw zbadał oba pliki PDF poza repozytorium i przedstawił plan. Kod zaczął pisać po zgodzie osoby A.

**Co powstało.** Skrypt pobierania z listą dozwolonych domen, odczyt PDF przez `pdfplumber`, podział tekstu i testy bez sieci. Wynik to 2118 fragmentów ustawy i 75 fragmentów broszury w `data/fragments.jsonl`.

**Co zadziałało.**
- Kod zgłasza błąd, gdy czegoś nie rozumie, zamiast zgadywać. Tak znaleźliśmy zmianę przepisu, której data stoi na poprzedniej stronie, oraz „art. 22ł”, którego wzorzec bez polskich liter nie rozpoznawał.
- Druga biblioteka (`pypdf`) znalazła te same 269 artykułów. Porównanie linia po linii nie wykazało zgubionego tekstu.
- Agent, a potem osoba A porównali 10 losowych fragmentów z obrazem stron PDF. Nie znaleźli różnic.

**Co nie zadziałało od razu.**
- Numery przypisów sklejały się z tekstem: „PIT-11” z przypisem 4 wyglądało jak „PIT-114”.
- Pierwsza wersja kontroli zgubionych artykułów używała tego samego wzorca co podział, więc nie wykryłaby „art. 22ł”. Teraz ma własny, szerszy wzorzec.
- W broszurze zdanie po liście doklejało się do ostatniego punktu, a indeks z „CO2” trafiał na koniec linii.
- Automatyczna kontrola uprawnień zablokowała agentowi zapis dokumentacji. Osoba A pozwoliła na niego po obejrzeniu listy zmian.

**Czego nie rozwiązaliśmy.** Tekst ustawy jest z 16.09.2026, a część przepisów zmieniła się później. Listę zawiera `docs/ograniczenia.md`.
